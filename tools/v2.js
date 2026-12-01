(function(){
  var body=document.getElementById('ovBody'); if(!body) return;
  var state={region:'',pri:'',gate:'',fx:''};
  var count=document.getElementById('ovCount');
  function apply(){
    var n=0;
    body.querySelectorAll('tr').forEach(function(tr){
      var ok=(!state.region||tr.dataset.region===state.region)&&(!state.pri||tr.dataset.pri.indexOf(state.pri)!==-1)
        &&(!state.gate||tr.dataset.gate===state.gate)&&(!state.fx||tr.dataset.fx===state.fx);
      tr.style.display=ok?'':'none'; if(ok) n++;
    });
    count.textContent='显示 '+n+' / '+body.children.length;
  }
  document.querySelectorAll('#overview .fgrp').forEach(function(g){
    g.addEventListener('click',function(e){
      var b=e.target.closest('button'); if(!b) return;
      g.querySelectorAll('button').forEach(function(x){x.classList.remove('on')});
      b.classList.add('on'); state[g.dataset.key]=b.dataset.v; apply();
    });
  });
  apply();
  // highlight card briefly when jumped to
  window.addEventListener('hashchange',function(){
    var el=document.getElementById(location.hash.slice(1));
    if(el&&el.classList.contains('fcard')){el.style.transition='box-shadow .3s';el.style.boxShadow='0 0 0 3px var(--accent)';setTimeout(function(){el.style.boxShadow=''},1400);}
  });
})();
