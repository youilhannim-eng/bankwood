/* 스크롤 연출 (외부 라이브러리 없음)
   1) 첫 화면: 제목 위 은행잎 한 장이 스크롤을 따라 흔들리며 떨어져 '600년'에 내려앉는다.
   2) 세월의 길: 위는 나무 사진 고정, 아래 연표가 스크롤에 따라 옆으로 흐른다. 연도·수령 숫자가 함께 오른다.
   3) 입소 길: 은행잎이 스크롤만큼 길을 따라 굴러간다(회전 = 이동 거리 ÷ 반지름).
   내용은 JS가 없어도 모두 보인다. 움직임 줄이기 설정이면 아무것도 하지 않는다. */
(function(){
  "use strict";
  if(matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  var root=document.documentElement; root.classList.add("sx-on");
  var clamp=function(v,a,b){return Math.max(a,Math.min(b,v))};
  var lerp=function(a,b,t){return a+(b-a)*t};
  var pageY=function(el){var r=el.getBoundingClientRect();return r.top+scrollY};
  var jobs=[], leafJob=null;

  /* 1. 떨어지는 은행잎 */
  var em=document.querySelector(".hero .eyebrow"), land=document.querySelector(".facts li:last-child b");
  if(em && land){
    var NS="http://www.w3.org/2000/svg", leaf=document.createElementNS(NS,"svg");
    leaf.setAttribute("viewBox","0 0 100 100"); leaf.setAttribute("class","sx-leaf"); leaf.setAttribute("aria-hidden","true");
    leaf.innerHTML='<g transform="rotate(-26 50 56)"><path d="M50 64C43 55 25 43 7 34C11 24 21 16 33 13C37 12 41 13 44 12C46 11.5 48 13 49.5 16C50.5 13 52 11.5 55 12C59 13 62 12 67 13C79 16 89 24 93 34C75 43 57 55 50 64Z" fill="#E9B526" stroke="#B88F27" stroke-width="2" stroke-linejoin="round"/><path d="M50 64C50.5 73 54 83 61 91" fill="none" stroke="#B88F27" stroke-width="3" stroke-linecap="round"/><path d="M50 62L28 26M50 62L42 18M50 62L58 18M50 62L72 26" stroke="#8A6A00" stroke-width="1" opacity=".5"/></g>';
    document.body.appendChild(leaf);
    var A,B;
    var measure=function(){
      var r=em.getBoundingClientRect(), t=land.getBoundingClientRect();
      A={x:r.right+scrollX+6, y:r.top+scrollY+r.height/2-24};
      B={x:t.left+scrollX+t.width/2-20, y:t.top+scrollY-34};
    };
    measure(); addEventListener("resize",measure); addEventListener("load",measure);
    jobs.push(leafJob=function(now){
      var span=Math.max(1,B.y-A.y), p=clamp(scrollY/(span*1.05),0,1);
      var ease=p*p*(3-2*p);
      var x=lerp(A.x,B.x,ease)+Math.sin(p*Math.PI*3)*42*(1-p);
      var y=lerp(A.y,B.y,ease);
      var rot=Math.sin(now/1000*2)*0.03*57.3*(p<1?6:1)+Math.sin(p*Math.PI*3)*24*(1-p);
      leaf.style.transform="translate("+x.toFixed(1)+"px,"+y.toFixed(1)+"px) rotate("+rot.toFixed(2)+"deg)";
      leaf.classList.toggle("landed",p>=1);
    });
  }

  /* 2. 세월의 길 */
  var road=document.querySelector("[data-road]");
  if(road){
    var track=road.querySelector(".sx-track ol"), yearEl=road.querySelector("[data-year]"), ageEl=road.querySelector("[data-age]");
    var cards=[].slice.call(track.children), stretch=0;
    var size=function(){
      stretch=Math.max(0,track.scrollWidth-road.querySelector(".sx-track").clientWidth);
      road.style.height=(innerHeight+stretch)+"px";
    };
    size(); addEventListener("resize",size); addEventListener("load",size);
    jobs.push(function(){
      var p=clamp((scrollY-pageY(road))/Math.max(1,stretch),0,1);
      track.style.transform="translate3d("+(-p*stretch).toFixed(1)+"px,0,0)";
      var year=Math.round(1982+p*45);
      yearEl.textContent=year; ageEl.textContent=550+(year-1982);
      var on=Math.min(cards.length-1,Math.round(p*(cards.length-1)));
      cards.forEach(function(c,i){c.classList.toggle("now",i===on)});
      road.style.setProperty("--p",p.toFixed(3));
    });
  }

  /* 3. 입소 길 */
  var route=document.querySelector(".route svg");
  if(route){
    var path=route.querySelector(".line"), rleaf=route.querySelector(".leaf"), stops=[].slice.call(route.querySelectorAll(".stop"));
    var L=path.getTotalLength(), R=34, box=route.closest(".route");
    box.classList.add("sx-live");
    rleaf.innerHTML='<g transform="translate(-36 -82) scale(.72)">'+'<g transform="rotate(-26 50 56)"><path d="M50 64C43 55 25 43 7 34C11 24 21 16 33 13C37 12 41 13 44 12C46 11.5 48 13 49.5 16C50.5 13 52 11.5 55 12C59 13 62 12 67 13C79 16 89 24 93 34C75 43 57 55 50 64Z" fill="#E9B526" stroke="#B88F27" stroke-width="2" stroke-linejoin="round"/><path d="M50 64C50.5 73 54 83 61 91" fill="none" stroke="#B88F27" stroke-width="3" stroke-linecap="round"/><path d="M50 62L28 26M50 62L42 18M50 62L58 18M50 62L72 26" stroke="#8A6A00" stroke-width="1" opacity=".5"/></g>'+'</g>';
    jobs.push(function(){
      var r=box.getBoundingClientRect(), vh=innerHeight;
      var p=clamp((vh*0.85-r.top)/(vh*0.6),0,1);
      var d=p*L, pt=path.getPointAtLength(d);
      path.style.strokeDashoffset=(1-p).toFixed(3);
      rleaf.setAttribute("transform","translate("+pt.x.toFixed(1)+" "+pt.y.toFixed(1)+") rotate("+((d/R)*57.3).toFixed(1)+" 0 -44)");
      stops.forEach(function(s,i){s.classList.toggle("hit",p>=i/(stops.length-1)-0.01)});
    });
  }

  if(!jobs.length) return;
  var busy=false;
  var frame=function(now){ jobs.forEach(function(j){j(now)}); busy=false; };
  var kick=function(){ if(!busy){busy=true;requestAnimationFrame(frame);} };
  addEventListener("scroll",kick,{passive:true}); addEventListener("resize",kick);
  /* 은행잎 흔들림은 화면에 보일 때만 계속 */
  var start=function(){
    kick();
    if(leafJob){ (function idle(now){ if(scrollY<innerHeight*1.5 && !document.hidden) leafJob(now); requestAnimationFrame(idle); })(performance.now()); }
  };
  /* 첫 화면이 다 뜬 뒤에 시작해 로딩을 방해하지 않는다 */
  if(document.readyState==="complete") setTimeout(start,800); else addEventListener("load",function(){setTimeout(start,800)});
})();
