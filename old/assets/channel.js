
    (function(){
        var navWrap = document.getElementById('navWrap');
        var links = Array.prototype.slice.call(document.querySelectorAll('.category-link[href^="#"]'));
        var sections = links.map(function(a){ return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
        function onScroll(){
            if(navWrap){ navWrap.classList.toggle('is-stuck', window.scrollY > 10); }
            var btn = document.getElementById('backToTop');
            if(btn){ btn.classList.toggle('show', window.scrollY > 400); }
            var y = window.scrollY + 120, current = sections[0];
            sections.forEach(function(s){ if(s && s.offsetTop <= y){ current = s; } });
            links.forEach(function(a){ a.classList.toggle('active', current && a.getAttribute('href') === '#'+current.id); });
        }
        window.addEventListener('scroll', onScroll, {passive:true});
        onScroll();
        var btn = document.getElementById('backToTop');
        if(btn){ btn.addEventListener('click', function(){ window.scrollTo({top:0,behavior:'smooth'}); }); }
    })();
