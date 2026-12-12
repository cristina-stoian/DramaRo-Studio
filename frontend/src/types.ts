export type Status='draft'|'script'|'storyboard'|'video'|'audio'|'editing'|'review'|'approved'|'published';
export interface Series {id:number;title:string;genre:string;synopsis:string;created_at:string}
export interface Season {id:number;series_id:number;number:number;title:string}
export interface Episode {id:number;season_id:number;series_id:number;season_number:number;number:number;title:string;script:string;storyboard:string;duration_seconds:number;premium:0|1;status:Status}
export interface Character {id:number;series_id:number;name:string;description:string;voice_notes:string}
export interface Media {id:number;series_id:number|null;episode_id:number|null;character_id:number|null;role:string;name:string;mime:string;size:number}
export interface Cost {id:number;series_id:number|null;episode_id:number|null;category:string;cents:number;notes:string;created_at:string}
export interface Job {id:number;episode_id:number;engine:string;prompt:string;status:string}
export interface Integration {engine:string;enabled:boolean;mode:string;models?:string[]}
export interface Metrics {series:number;seasons:number;episodes:number;characters:number;media:number;jobs:number;in_production:number;approved:number;published:number;cost_cents:number}
export interface StudioData {series:Series[];seasons:Season[];episodes:Episode[];characters:Character[];media:Media[];costs:Cost[];jobs:Job[];integrations:Integration[];dashboard:Metrics}
export type Page='dashboard'|'series'|'characters'|'factory'|'media'|'publish'|'costs'|'settings';
