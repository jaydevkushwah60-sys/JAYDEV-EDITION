const $ = id => document.getElementById(id);
$("video").addEventListener("change", e => $("filename").textContent = e.target.files[0]?.name || "MP4, MOV, MKV, WebM (local file only)");
fetch("/api/status").then(r=>r.json()).then(d=>$("status").textContent=d.message).catch(()=>$("status").textContent="Could not reach local backend.");
$("run").addEventListener("click", async()=>{
 const file=$("video").files[0];
 if(!file){$("status").textContent="Choose a local video first.";return;}
 const form=new FormData();
 form.append("video",file);form.append("clip_count",$("count").value);
 form.append("min_duration",$("min").value);form.append("max_duration",$("max").value);
 form.append("aspect",$("aspect").value);form.append("quality",$("quality").value);
 $("run").disabled=true;$("status").textContent="Rendering MP4 clips. This can take a while on an 8 GB RAM PC…";
 $("results").textContent="";
 try{
  const response=await fetch("/api/process",{method:"POST",body:form});
  const data=await response.json();
  if(!response.ok) throw new Error(data.error||"Processing failed.");
  data.clips.forEach(c=>{
   const div=document.createElement("div");div.className="clip";
   const a=document.createElement("a");a.href=c.url;a.textContent=`Download ${c.name} · ${c.seconds}s`;a.download=c.name;
   div.appendChild(a);$("results").appendChild(div);
  });
  $("status").textContent=data.note;
 }catch(err){$("status").textContent=err.message;}
 finally{$("run").disabled=false;}
});
