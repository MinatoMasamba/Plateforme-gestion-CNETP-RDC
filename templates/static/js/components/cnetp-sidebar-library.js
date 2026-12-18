(function (root) {
    'use strict';
    const positions = new Map();
    const byId = id => document.getElementById(id);
    function remember() {
        document.querySelectorAll('[data-sidebar-shelf]').forEach(section => {
            positions.set(section.dataset.sidebarShelf, section.querySelector('[data-shelf-list]')?.scrollTop || 0);
        });
    }
    function decorate(top, bottom, tab) {
        const outer=byId('expert-sidebar-scroll');
        if(!outer)return;
        outer.style.setProperty('--sidebar-scroll-height', outer.clientHeight+'px');
        function shelf(section, kind) {
            section.classList.add('sidebar-shelf');section.dataset.sidebarShelf=kind;
            const header=section.firstElementChild;if(!header)return;
            header.classList.add('sidebar-shelf-heading');
            const content=document.createElement('div');content.dataset.shelfList=kind;content.className='sidebar-shelf-list';
            content.tabIndex=0;content.setAttribute('role','region');content.setAttribute('aria-label',kind==='documents'?'Liste des normes, 25 au maximum':'Liste des collaborateurs, 25 au maximum');
            while(header.nextSibling)content.append(header.nextSibling);
            section.append(content);
            const footer=document.createElement('div');footer.className='sidebar-shelf-footer';
            const link=document.createElement('a');link.className='sidebar-library-more';link.href=kind==='documents'?'/app/documents/':'/app/collaborateurs/';
            link.setAttribute('aria-label',kind==='documents'?'Ouvrir tous les documents':'Ouvrir tous les collaborateurs');
            const plus=document.createElement('span');plus.textContent='→';plus.setAttribute('aria-hidden','true');
            link.append(document.createTextNode('Plus'),plus);footer.append(link);section.append(footer);
            content.scrollTop=positions.get(kind)||0;
        }
        top.classList.remove('sidebar-shelf');delete top.dataset.sidebarShelf;
        if(['editor','history','notes','directory','norm-reader','norm-vote'].includes(tab))shelf(top,'documents');
        shelf(bottom,'experts');
    }
    function init() {
        const outer=byId('expert-sidebar-scroll');if(!outer)return;
        const resize=()=>outer.style.setProperty('--sidebar-scroll-height',outer.clientHeight+'px');
        new ResizeObserver(resize).observe(outer);resize();
        // Acheminer la molette vers la liste seulement quand son titre atteint
        // l’en-tête. À la fin de la liste, le menu peut rejoindre la section suivante.
        outer.addEventListener('wheel',event=>{
            if(event.ctrlKey || !event.cancelable || Math.abs(event.deltaX)>Math.abs(event.deltaY))return;
            const section=event.target.closest('[data-sidebar-shelf]');if(!section)return;
            const list=section.querySelector('[data-shelf-list]'),header=section.querySelector('.sidebar-shelf-heading');
            if(!list || !header)return;
            let remaining=event.deltaY*(event.deltaMode===1?16:event.deltaMode===2?outer.clientHeight:1);
            event.preventDefault();
            const gap=header.getBoundingClientRect().top-outer.getBoundingClientRect().top;
            if(remaining>0 && gap>1){const before=outer.scrollTop;outer.scrollTop+=Math.min(gap,remaining);remaining-=outer.scrollTop-before;}
            if(remaining && (header.getBoundingClientRect().top<=outer.getBoundingClientRect().top+1 || (remaining<0 && list.scrollTop>0))){
                const before=list.scrollTop;list.scrollTop+=remaining;remaining-=list.scrollTop-before;
            }
            if(remaining)outer.scrollTop+=remaining;
        },{passive:false});
    }
    root.CnetpSidebarLibrary={remember,decorate};
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(window);
