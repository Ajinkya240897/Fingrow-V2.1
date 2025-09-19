import React, {useState} from 'react'
import axios from 'axios'
export default function App(){
  const [ticker, setTicker] = useState('TCS')
  const [key, setKey] = useState('')
  const [horizon, setHorizon] = useState('1-3_months')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const handlePredict = async ()=>{
    setLoading(true); setError(null)
    try{
      const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
      const r = await axios.post(`${API_BASE}/predict`, {ticker, fmp_api_key: key, horizon})
      setResult(r.data)
    }catch(e){ setError(e?.response?.data?.detail || e.message) }finally{ setLoading(false) }
  }
  return (
    <div style={{padding:20,maxWidth:700,margin:'0 auto'}}>
      <h1>Fingrow Pro V2.0</h1>
      <div style={{background:'#fff',padding:12,borderRadius:8}}>
        <label>Ticker</label>
        <input value={ticker} onChange={e=>setTicker(e.target.value)} style={{width:'100%',padding:8,marginTop:6}} />
        <label style={{marginTop:8}}>FMP API Key (optional)</label>
        <input value={key} onChange={e=>setKey(e.target.value)} style={{width:'100%',padding:8,marginTop:6}} placeholder="Optional - server key used if empty" />
        <label style={{marginTop:8}}>Time Interval</label>
        <select value={horizon} onChange={e=>setHorizon(e.target.value)} style={{width:'100%',padding:8,marginTop:6}}>
          <option value="3-15_days">3-15 days</option>
          <option value="1-3_months">1-3 months</option>
          <option value="3-6_months">3-6 months</option>
          <option value="1-3_years">1-3 years</option>
        </select>
        <button onClick={handlePredict} disabled={loading} style={{marginTop:12,width:'100%',padding:10,background:'#0ea5a4',color:'#fff',border:0,borderRadius:6}}>{loading?'Predicting...':'Get Prediction'}</button>
      </div>
      {error && <div style={{marginTop:12,color:'#b91c1c'}}>{error}</div>}
      {result && <div style={{marginTop:12,background:'#fff',padding:12,borderRadius:8}}><h3>Recommendation</h3><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(result,null,2)}</pre></div>}
    </div>
  )
}
