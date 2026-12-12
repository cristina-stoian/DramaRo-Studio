export const STATUS = {draft:'Ciornă',script:'Scenariu',storyboard:'Storyboard',video:'Generare video',audio:'Generare audio',editing:'Montaj',review:'Quality review',approved:'Aprobat',published:'Publicat local'};
export const money = cents => new Intl.NumberFormat('ro-RO',{style:'currency',currency:'EUR'}).format(cents/100);
export const mediaUrl = id => `/api/media/${id}/file`;
export function centsFromEuro(value) {const s=String(value).trim(); if(!/^\d+(?:[.,]\d{1,2})?$/.test(s)) throw Error('Introdu o sumă pozitivă, cu maximum două zecimale.'); const [whole,fraction='']=s.replace(',','.').split('.');const n=Number(whole)*100+Number(fraction.padEnd(2,'0'));if(!Number.isSafeInteger(n)||n>100000000)throw Error('Sumă prea mare.');return n;}
