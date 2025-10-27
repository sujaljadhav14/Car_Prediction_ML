import React, { useState, useEffect } from 'react'

const API_URL = 'http://localhost:5000'

export default function App() {
    const [form, setForm] = useState({
        name: 'Maruti Suzuki Swift',
        company: 'Maruti',
        year: 2019,
        kms_driven: 100,
        fuel_type: 'Petrol'
    })
    const [result, setResult] = useState(null)
    const [meta, setMeta] = useState({})
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)

    useEffect(() => {
        // try to fetch meta data for dropdowns
        fetch(`${API_URL}/meta`).then(r => r.json()).then(j => setMeta(j)).catch(() => { })
    }, [])

    const handleChange = (e) => {
        const { name, value } = e.target
        setForm(prev => ({ ...prev, [name]: value }))
    }

    const submit = async (e) => {
        e.preventDefault()
        setLoading(true)
        setError(null)
        setResult(null)
        try {
            const resp = await fetch(`${API_URL}/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: form.name,
                    company: form.company,
                    year: Number(form.year),
                    kms_driven: Number(form.kms_driven),
                    fuel_type: form.fuel_type
                })
            })
            const data = await resp.json()
            if (!resp.ok) throw new Error(data.error || JSON.stringify(data))
            setResult(data)
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    // helpers to render dropdowns if meta exists
    const renderOptions = (key) => {
        if (!meta || !meta[key]) return null
        return meta[key].map((v) => <option key={v} value={v}>{v}</option>)
    }

    return (
        <div className="container">
            <h1>Car Price Predictor</h1>
            <form onSubmit={submit} className="form">
                <label>
                    Name
                    <input name="name" value={form.name} onChange={handleChange} />
                </label>
                <label>
                    Company
                    {meta.company ? (
                        <select name="company" value={form.company} onChange={handleChange}>
                            {renderOptions('company')}
                        </select>
                    ) : (
                        <input name="company" value={form.company} onChange={handleChange} />
                    )}
                </label>
                <label>
                    Year
                    <input name="year" type="number" value={form.year} onChange={handleChange} />
                </label>
                <label>
                    Kms Driven
                    <input name="kms_driven" type="number" value={form.kms_driven} onChange={handleChange} />
                </label>
                <label>
                    Fuel Type
                    {meta.fuel_type ? (
                        <select name="fuel_type" value={form.fuel_type} onChange={handleChange}>
                            {renderOptions('fuel_type')}
                        </select>
                    ) : (
                        <input name="fuel_type" value={form.fuel_type} onChange={handleChange} />
                    )}
                </label>

                <button type="submit" disabled={loading}>{loading ? 'Predicting...' : 'Predict'}</button>
            </form>

            {error && <div className="error">Error: {error}</div>}

            {result && (
                <div className="result">
                    <h2>Prediction</h2>
                    <p>Predicted price: <strong>₹{result.predicted_price_rounded}</strong></p>
                    <p>Raw value: {result.predicted_price}</p>
                </div>
            )}

            <div className="notes">
                <p>Model served from <code>{API_URL}</code>. If your backend runs on a different host/port, change <code>API_URL</code> in <code>src/App.jsx</code>.</p>
            </div>
        </div>
    )
}
