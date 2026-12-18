(function (root) {
    'use strict';
    const byId=id=>document.getElementById(id);
    const make=(tag,text,cls)=>{const node=document.createElement(tag);if(text!=null)node.textContent=text;if(cls)node.className=cls;return node;};
    let next=null,turn=0,busy=false,timer=null,loaded=0,kind='';
    const statuses={DRAFT:'Brouillon',INTERNAL_REVIEW:'Revue du GT',CTM_REVIEW:'Revue de la SC',LEGISTIC_REVIEW:'Revue légistique',ACTIVE:'Actif',PENDING:'En attente',PUBLISHED:'Publiée',ARCHIVED:'Archivée',SUSPENDED:'Suspendu'};
    function name(row){return row.user_name || [row.user?.first_name,row.user?.last_name].filter(Boolean).join(' ') || row.user?.username || 'Expert';}
    function card(row){
        const docs=kind==='documents',node=make(docs?'a':'article',null,'directory-card');
        if(docs)node.href='/app/?norme_id='+encodeURIComponent(row.id);
        const icon=make('div',docs?'▤':name(row).split(/\s+/).slice(0,2).map(part=>part[0]).join('').toUpperCase(),'directory-card-icon');icon.setAttribute('aria-hidden','true');
        const label=make('small',docs?row.reference_number:row.structure_name || row.structure?.name || 'Expert CNE-ITP');
        node.append(icon,label,make('h3',docs?row.title:name(row)));
        const description=docs?(row.description || row.wg_name || 'Document normatif'):(row.specialties || row.affectations?.[0]?.wg_name || 'Contribution aux travaux de la plateforme');
        node.append(make('p',description,'directory-card-description'));
        const footer=make('div',null,'directory-card-footer');
        footer.append(make('span',row.ctm_name || (docs?row.wg_name:'') || 'CNE-ITP'),make('span',statuses[row.status] || row.status || '', 'directory-badge'));
        node.append(footer);return node;
    }
    async function load(reset){
        if(busy && !reset)return;
        const requestTurn=reset?++turn:turn;
        let path=next;
        if(reset){loaded=0;byId('directory-grid').replaceChildren();byId('directory-empty').hidden=true;byId('directory-scroll').scrollTop=0;
            const query=new URLSearchParams({page_size:'25',search:byId('directory-search').value.trim()});
            path='/api/v1/'+(kind==='documents'?'norms/':'experts/')+'?'+query.toString();}
        if(!path)return;
        const url=new URL(path,root.location.origin);
        if(url.origin!==root.location.origin || !url.pathname.startsWith('/api/v1/'))return;
        busy=true;byId('directory-more').disabled=true;byId('directory-status').textContent='Chargement…';
        byId('directory-grid').setAttribute('aria-busy','true');
        try{
            const response=await root.fetchWithTimeout(url.pathname+url.search),data=await response.json();
            if(requestTurn!==turn)return;
            if(!response.ok)throw new Error(data.detail || 'La liste ne peut pas être chargée.');
            const rows=Array.isArray(data)?data:data.results || [];
            rows.forEach(row=>byId('directory-grid').append(card(row)));loaded+=rows.length;next=data.next || null;
            byId('directory-empty').hidden=loaded>0;
            byId('directory-status').textContent=loaded+' sur '+(data.count ?? loaded)+(kind==='documents'?' document(s) accessible(s)':' collaborateur(s)');
            byId('directory-more').hidden=!next;
            byId('directory-more').textContent='Afficher 25 autres';
        }catch(error){if(requestTurn===turn){byId('directory-status').textContent=error.message;byId('directory-more').hidden=false;byId('directory-more').textContent='Réessayer';next=path;}}
        finally{if(requestTurn===turn){busy=false;byId('directory-more').disabled=false;byId('directory-grid').setAttribute('aria-busy','false');}}
    }
    function init(){
        kind=byId('module-directory')?.dataset.directoryKind || '';if(!kind)return;
        byId('directory-search-form').addEventListener('submit',event=>{event.preventDefault();clearTimeout(timer);load(true);});
        byId('directory-search').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>load(true),300);});
        byId('directory-more').addEventListener('click',()=>load(false));load(true);
    }
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(window);
