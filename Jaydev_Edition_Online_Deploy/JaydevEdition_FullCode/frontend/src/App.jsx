import { useState } from 'react'
import './App.css'

// Frontend and API are served from the same origin in the online Docker build.
const API = ''

export default function App() {
  const [file, setFile] = useState(null)
  const [mode, setMode] = useState('AUTO')
  const [count, setCount] = useState('10')
  const [min, setMin] = useState(15)
  const [max, setMax] = useState(90)
  const [aspect, setAspect] = useState('9:16')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  async function processVideo(e) {
    e.preventDefault()
    setError('')
    setResult(null)
    if (!file) return setError('Please select a video first.')
    if (min < 5 || max < min || max > 180) return setError('Please check the clip duration settings.')
    setBusy(true)
    try {
      const data = new FormData()
      data.append('video', file)
      data.append('clip_count', count)
      data.append('min_seconds', String(min))
      data.append('max_seconds', String(max))
      data.append('aspect', aspect)
      const res = await fetch(`${API}/api/process`, { method: 'POST', body: data })
      const json = await res.json()
      if (!res.ok) throw new Error(json.detail || 'Processing failed')
      setResult(json)
    } catch (err) {
      setError(err.message || 'Could not connect to the Jaydev Edition server.')
    } finally {
      setBusy(false)
    }
  }

  return <main className="app">
    <header><div className="logo">J</div><div><h1>JAYDEV <span>EDITION</span></h1><p>PERSONAL VIDEO WORKSPACE</p></div><b className="private">PRIVATE SPACE</b></header>
    <section className="hero"><div><p className="eyebrow">YOUR PERSONAL VIDEO STUDIO</p><h2>Turn long videos into<br/><em>short-form content.</em></h2><p className="sub">Upload a video, choose your clip settings, and generate MP4 clips.</p></div><div className="orb">✦</div></section>
    <form className="panel" onSubmit={processVideo}>
      <div className="panelhead"><div><small>01 / SOURCE</small><h3>Upload your video</h3></div><span className="tag">SERVER PROCESSING</span></div>
      <label className="drop"><input type="file" accept="video/mp4,video/quicktime,video/x-matroska,video/webm,video/x-msvideo,video/x-m4v" onChange={e=>setFile(e.target.files?.[0] || null)}/><span className="upload">↑</span><strong>{file ? file.name : 'Choose a video file'}</strong><small>{file ? `${(file.size/1024/1024).toFixed(1)} MB selected` : 'MP4, MOV, MKV, WEBM, AVI · max 500 MB'}</small></label>
      <div className="panelhead settings"><div><small>02 / EDITING MODE</small><h3>Clip settings</h3></div></div>
      <div className="field"><label>CLIPPING MODE</label><div className="seg"><button type="button" className={mode==='AUTO'?'selected':''} onClick={()=>setMode('AUTO')}>✦ Auto</button><button type="button" className={mode==='MANUAL'?'selected':''} onClick={()=>setMode('MANUAL')}>Manual</button></div><small className="hint">Manual timeline selection is not implemented in this build. Both modes currently use automatic spacing.</small></div>
      <div className="fields"><div className="field"><label>CLIP COUNT</label><select value={count} onChange={e=>setCount(e.target.value)}><option value="10">10 clips</option><option value="15">15 clips</option><option value="20">20 clips</option></select></div><div className="field"><label>ASPECT RATIO</label><select value={aspect} onChange={e=>setAspect(e.target.value)}><option>9:16</option><option>16:9</option><option>1:1</option></select></div><div className="field"><label>MIN DURATION (SEC)</label><input type="number" min="5" max="180" value={min} onChange={e=>setMin(+e.target.value)}/></div><div className="field"><label>MAX DURATION (SEC)</label><input type="number" min="5" max="180" value={max} onChange={e=>setMax(+e.target.value)}/></div></div>
      <button className="generate" disabled={busy}>{busy?'PROCESSING VIDEO…':'✦  GENERATE CLIPS'}</button>
      {busy&&<p className="hint">Keep this browser tab open while the server processes your video.</p>}
      {error&&<p className="error">{error}</p>}
    </form>
    {result&&<section className="panel results"><div className="panelhead"><div><small>03 / YOUR EXPORTS</small><h3>{result.clips.length} clips generated</h3></div></div><p className="hint">Source duration: {result.source_duration_seconds}s. {result.note}</p><div className="clipgrid">{result.clips.map(c=><article className="clip" key={c.name}><b>{c.name}</b><small>{c.duration_seconds}s · starts at {c.start_seconds}s</small><a href={c.url} download>Download MP4 ↓</a></article>)}</div></section>}
    <footer>JAYDEV EDITION <span>· PRIVATE DEPLOYMENT BUILD</span></footer>
  </main>
}
