import os
import sqlite3
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import FileResponse, JSONResponse
from .db import Database
from .integrations import ollama_status
from .models import SeriesInput, SeasonInput, EpisodeInput, StatusInput, CharacterInput, CostInput, JobInput

ROOT = Path(__file__).resolve().parents[2]
MAX_UPLOAD = 200 * 1024 * 1024
TYPES = {'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.mp4':'video/mp4','.webm':'video/webm','.mp3':'audio/mpeg','.wav':'audio/wav','.m4a':'audio/mp4','.srt':'text/plain','.vtt':'text/vtt'}
ROLES = {'asset','reference','poster','hero','final_video','audio','subtitles','draft_video'}

def create_app(data_dir: Path | None = None):
    data = Path(data_dir or os.environ.get('DRAMARO_DATA_DIR', ROOT/'data')).resolve()
    media_dir = data/'media'
    media_dir.mkdir(parents=True,exist_ok=True)
    db = Database(data/'studio.sqlite3')
    app = FastAPI(title='DramaRO Studio',version='0.1.0',description='Local production workspace; no AI or public publishing is enabled.')
    app.state.db = db

    @app.middleware('http')
    async def local_requests(request: Request, call_next):
        # Browser-origin guard for local-only deployment; not an authentication mechanism.
        origin=request.headers.get('origin')
        allowed={'http://localhost:5173','http://127.0.0.1:5173','http://localhost:8000','http://127.0.0.1:8000'}
        if origin and origin not in allowed:
            return JSONResponse({'detail':'Origine nepermisă.'},status_code=403)
        return await call_next(request)

    @app.exception_handler(sqlite3.IntegrityError)
    async def integrity_error(request, exc):
        return JSONResponse({'detail':'Datele intră în conflict cu o înregistrare existentă sau o referință nu există.'},status_code=409)

    def require(table, row_id):
        row=db.one(f'SELECT * FROM {table} WHERE id=?',(row_id,))
        if not row: raise HTTPException(404,'Înregistrarea nu există.')
        return row

    def episode_series(ep_id):
        ep=require('episodes',ep_id)
        return require('seasons',ep['season_id'])['series_id']

    def editable_episode(ep_id):
        ep=require('episodes',ep_id)
        if ep['status'] in ('approved','published'):
            raise HTTPException(409,'Retrage aprobarea sau publicarea înainte de modificare.')
        return ep

    @app.get('/api/health')
    def health(): return {'status':'ok','mode':'local','ai_enabled':False}

    @app.get('/api/dashboard')
    def dashboard():
        counts={t:db.one(f'SELECT COUNT(*) AS n FROM {t}')['n'] for t in ('series','seasons','episodes','characters','media','jobs')}
        return {**counts,'in_production':db.one("SELECT COUNT(*) AS n FROM episodes WHERE status NOT IN ('draft','approved','published')")['n'],'approved':db.one("SELECT COUNT(*) AS n FROM episodes WHERE status='approved'")['n'],'published':db.one("SELECT COUNT(*) AS n FROM episodes WHERE status='published'")['n'],'cost_cents':db.one('SELECT COALESCE(SUM(cents),0) AS n FROM costs')['n']}

    @app.get('/api/series')
    def series(): return db.rows('SELECT * FROM series ORDER BY id DESC')
    @app.post('/api/series',status_code=201)
    def create_series(body: SeriesInput): return db.insert('series',body.model_dump())
    @app.put('/api/series/{id}')
    def update_series(id:int,body:SeriesInput):
        require('series',id); return db.update('series',id,body.model_dump())

    @app.get('/api/seasons')
    def seasons(series_id:int|None=None):
        return db.rows('SELECT * FROM seasons'+(' WHERE series_id=?' if series_id is not None else '')+' ORDER BY number,id', (series_id,) if series_id is not None else ())
    @app.post('/api/series/{id}/seasons',status_code=201)
    def create_season(id:int,body:SeasonInput):
        require('series',id); return db.insert('seasons',{'series_id':id,**body.model_dump()})
    @app.put('/api/seasons/{id}')
    def update_season(id:int,body:SeasonInput):
        require('seasons',id); return db.update('seasons',id,body.model_dump())

    @app.get('/api/episodes')
    def episodes(series_id:int|None=None):
        return db.rows('SELECT e.*, s.series_id, s.number AS season_number FROM episodes e JOIN seasons s ON s.id=e.season_id'+(' WHERE s.series_id=?' if series_id is not None else '')+' ORDER BY s.number,e.number,e.id', (series_id,) if series_id is not None else ())
    @app.post('/api/seasons/{id}/episodes',status_code=201)
    def create_episode(id:int,body:EpisodeInput):
        require('seasons',id); return db.insert('episodes',{'season_id':id,**body.model_dump()})
    @app.put('/api/episodes/{id}')
    def update_episode(id:int,body:EpisodeInput):
        editable_episode(id); return db.update('episodes',id,body.model_dump())
    @app.put('/api/episodes/{id}/status')
    def update_status(id:int,body:StatusInput):
        ep=require('episodes',id)
        if ep['status']=='published': raise HTTPException(409,'Retrage mai întâi publicarea locală.')
        if body.status=='approved':
            if ep['status'] not in ('review','approved'): raise HTTPException(409,'Trimite episodul la Quality Review înainte de aprobare.')
            if not db.one("SELECT id FROM media WHERE episode_id=? AND role='final_video'",(id,)): raise HTTPException(409,'Atașează un video final înainte de aprobare.')
        return db.update('episodes',id,{'status':body.status})

    @app.get('/api/characters')
    def characters(series_id:int|None=None):
        return db.rows('SELECT * FROM characters'+(' WHERE series_id=?' if series_id is not None else '')+' ORDER BY id DESC',(series_id,) if series_id is not None else ())
    @app.post('/api/series/{id}/characters',status_code=201)
    def create_character(id:int,body:CharacterInput):
        require('series',id); return db.insert('characters',{'series_id':id,**body.model_dump()})
    @app.put('/api/characters/{id}')
    def update_character(id:int,body:CharacterInput):
        require('characters',id); return db.update('characters',id,body.model_dump())

    @app.get('/api/media')
    def media(): return db.rows('SELECT * FROM media ORDER BY id DESC')

    @app.post('/api/media',status_code=201)
    def upload(file:UploadFile=File(...),series_id:int|None=Form(None),episode_id:int|None=Form(None),character_id:int|None=Form(None),role:str=Form('asset')):
        if role not in ROLES: raise HTTPException(422,'Rol media invalid.')
        if episode_id is not None:
            editable_episode(episode_id)
            inferred=episode_series(episode_id)
            if series_id is not None and series_id!=inferred: raise HTTPException(422,'Episodul aparține altui serial.')
            series_id=inferred
        if character_id is not None:
            ch=require('characters',character_id)
            if series_id is not None and series_id!=ch['series_id']: raise HTTPException(422,'Personajul aparține altui serial.')
            series_id=ch['series_id']
        if series_id is not None: require('series',series_id)
        name=Path((file.filename or 'file').replace('\\','/')).name[:200]
        ext=Path(name).suffix.lower(); mime=TYPES.get(ext)
        if not mime: raise HTTPException(415,'Formatul fișierului nu este acceptat.')
        if role=='final_video' and (not mime.startswith('video/') or episode_id is None): raise HTTPException(422,'Video final: selectează un episod și un fișier video.')
        if role=='reference' and (not mime.startswith('image/') or character_id is None): raise HTTPException(422,'Referință: selectează un personaj și o imagine.')
        if role in ('poster','hero') and (not mime.startswith('image/') or series_id is None): raise HTTPException(422,'Poster/hero: selectează un serial și o imagine.')
        if role=='audio' and not mime.startswith('audio/'): raise HTTPException(422,'Selectează un fișier audio.')
        if role=='subtitles' and ext not in ('.srt','.vtt'): raise HTTPException(422,'Selectează SRT sau VTT.')
        stored=uuid4().hex+ext; dest=media_dir/stored; size=0
        try:
            with dest.open('xb') as f:
                while chunk:=file.file.read(1024*1024):
                    size+=len(chunk)
                    if size>MAX_UPLOAD: raise HTTPException(413,'Limită: 200 MB per fișier.')
                    f.write(chunk)
            if not size: raise HTTPException(422,'Fișierul este gol.')
            return db.insert('media',{'series_id':series_id,'episode_id':episode_id,'character_id':character_id,'role':role,'name':name,'stored_name':stored,'mime':mime,'size':size})
        except Exception:
            dest.unlink(missing_ok=True); raise
        finally: file.file.close()

    @app.get('/api/media/{id}/file')
    def get_media(id:int):
        item=require('media',id); path=(media_dir/item['stored_name']).resolve()
        if path.parent!=media_dir.resolve() or not path.is_file(): raise HTTPException(404,'Fișierul nu există.')
        return FileResponse(path,media_type=item['mime'],headers={'X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'none'; sandbox"})

    @app.get('/api/costs')
    def costs(): return db.rows('SELECT * FROM costs ORDER BY id DESC')
    @app.post('/api/costs',status_code=201)
    def create_cost(body:CostInput):
        vals=body.model_dump()
        if body.episode_id is not None:
            inferred=episode_series(body.episode_id)
            if body.series_id is not None and body.series_id!=inferred: raise HTTPException(422,'Episodul aparține altui serial.')
            vals['series_id']=inferred
        if vals['series_id'] is not None: require('series',vals['series_id'])
        return db.insert('costs',vals)

    @app.get('/api/jobs')
    def jobs(): return db.rows('SELECT * FROM jobs ORDER BY id DESC')
    @app.post('/api/jobs',status_code=201)
    def create_job(body:JobInput):
        require('episodes',body.episode_id); return db.insert('jobs',body.model_dump())
    @app.get('/api/integrations')
    def integrations():
        return [ollama_status(), *[{'engine':x,'enabled':False,'mode':'not_configured'} for x in ('qwen-image','wan','ltx','tts','ffmpeg','comfyui','gpu-cloud','mobile-backend')]]

    @app.post('/api/episodes/{id}/publish')
    def publish(id:int):
        ep=require('episodes',id)
        if ep['status']!='approved': raise HTTPException(409,'Episodul trebuie aprobat.')
        if not db.one("SELECT id FROM media WHERE episode_id=? AND role='final_video'",(id,)): raise HTTPException(409,'Lipsește video final.')
        return db.update('episodes',id,{'status':'published'})
    @app.post('/api/episodes/{id}/unpublish')
    def unpublish(id:int):
        if require('episodes',id)['status']!='published': raise HTTPException(409,'Episodul nu este publicat local.')
        return db.update('episodes',id,{'status':'approved'})
    @app.get('/api/catalog/export')
    def export():
        items=db.rows("SELECT e.*,s.number AS season_number,s.series_id FROM episodes e JOIN seasons s ON s.id=e.season_id WHERE e.status='published' ORDER BY s.number,e.number")
        result=[]
        for ep in items:
            final=db.one("SELECT id FROM media WHERE episode_id=? AND role='final_video' ORDER BY id DESC LIMIT 1",(ep['id'],))
            if final: result.append({k:ep[k] for k in ('id','title','series_id','season_number','number','duration_seconds','premium')} | {'local_media_id':final['id']})
        ids={e['series_id'] for e in result}
        return {'schema_version':1,'mode':'local_export_not_public','series':[s for s in series() if s['id'] in ids],'episodes':result}
    return app

app=create_app()
