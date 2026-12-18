// Komentari na lokaciju (A7 - Milica).
// Upotreba na stranici lokacije (C3 - Jovana):  <CommentsSection locationId={location.id} />
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { createComment, deleteComment, getComments } from '../api/comments'
import { useAuth } from '../context/AuthContext'
import { imageUrl } from '../utils/imageUrl'

const IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']
const MAX_IMAGE_MB = 5
const TITLE_MAX = 100
const TEXT_MAX = 2000

function Avatar({ user }) {
  const src = imageUrl(user.profile_image_url)
  if (src) return <img className="avatar avatar-sm" src={src} alt="" />
  return (
    <div className="avatar avatar-sm">
      {user.first_name[0]}
      {user.last_name[0]}
    </div>
  )
}

function validate(form) {
  const e = {}
  if (!form.title.trim()) e.title = 'Naslov je obavezan.'
  else if (form.title.trim().length > TITLE_MAX) e.title = `Najviše ${TITLE_MAX} karaktera.`
  if (!form.text.trim()) e.text = 'Tekst komentara je obavezan.'
  else if (form.text.trim().length > TEXT_MAX) e.text = `Najviše ${TEXT_MAX} karaktera.`
  if (form.image) {
    if (!IMAGE_TYPES.includes(form.image.type)) e.image = 'Dozvoljeni formati: JPG, PNG, WEBP.'
    else if (form.image.size > MAX_IMAGE_MB * 1024 * 1024) e.image = `Najviše ${MAX_IMAGE_MB} MB.`
  }
  return e
}

const EMPTY = { title: '', text: '', image: null }

function CommentForm({ locationId, onCreated }) {
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)
  const [fileKey, setFileKey] = useState(0) // promena kljuca prazni polje za fajl

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })
  const onFile = (e) => setForm({ ...form, image: e.target.files[0] || null })

  const onSubmit = async (e) => {
    e.preventDefault()
    setFormError('')
    const clientErrors = validate(form)
    setErrors(clientErrors)
    if (Object.keys(clientErrors).length > 0) return

    setSaving(true)
    try {
      const comment = await createComment(locationId, {
        title: form.title.trim(),
        text: form.text.trim(),
        image: form.image,
      })
      onCreated(comment)
      setForm(EMPTY)
      setFileKey((k) => k + 1)
    } catch (err) {
      const data = err.response?.data
      setErrors(data?.fields || {})
      setFormError(data?.error || 'Server nije dostupan.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="form comment-form" onSubmit={onSubmit} noValidate>
      <h3>Ostavi komentar</h3>
      {formError && <p className="error">{formError}</p>}

      <div className="field">
        <label htmlFor="comment-title">Naslov</label>
        <input id="comment-title" name="title" value={form.title} onChange={onChange} maxLength={TITLE_MAX} />
        {errors.title && <span className="field-error">{errors.title}</span>}
      </div>

      <div className="field">
        <label htmlFor="comment-text">Tekst</label>
        <textarea id="comment-text" name="text" rows={4} value={form.text} onChange={onChange} maxLength={TEXT_MAX} />
        {errors.text && <span className="field-error">{errors.text}</span>}
      </div>

      <div className="field">
        <label htmlFor="comment-image">Slika ulova (opciono)</label>
        <input key={fileKey} id="comment-image" type="file" accept={IMAGE_TYPES.join(',')} onChange={onFile} />
        {errors.image && <span className="field-error">{errors.image}</span>}
      </div>

      <button className="btn" type="submit" disabled={saving}>
        {saving ? 'Šaljem...' : 'Objavi komentar'}
      </button>
    </form>
  )
}

export default function CommentsSection({ locationId }) {
  const { user } = useAuth()
  const [comments, setComments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getComments(locationId)
      .then((data) => active && setComments(data))
      .catch(() => active && setError('Komentari trenutno nisu dostupni.'))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [locationId])

  const onCreated = (comment) => setComments((list) => [comment, ...list])

  const onDelete = async (comment) => {
    if (!window.confirm('Da li sigurno želiš da obrišeš komentar?')) return
    setError('')
    try {
      await deleteComment(comment.id)
      setComments((list) => list.filter((c) => c.id !== comment.id))
    } catch (err) {
      setError(err.response?.data?.error || 'Brisanje nije uspelo.')
    }
  }

  const canDelete = (comment) => user && (user.id === comment.user.id || user.role === 'admin')

  return (
    <section className="comments">
      <h2>Komentari ({comments.length})</h2>

      {user ? (
        <CommentForm locationId={locationId} onCreated={onCreated} />
      ) : (
        <p>
          <Link to="/login">Prijavi se</Link> da ostaviš komentar.
        </p>
      )}

      {error && <p className="error">{error}</p>}
      {loading && <p>Učitavam komentare...</p>}
      {!loading && comments.length === 0 && !error && <p className="muted">Još nema komentara.</p>}

      {comments.map((comment) => (
        <article key={comment.id} className="comment">
          <div className="comment-header">
            <Avatar user={comment.user} />
            <div>
              <strong>
                {comment.user.first_name} {comment.user.last_name}
              </strong>
              <div className="muted">{new Date(comment.created_at).toLocaleString('sr-RS')}</div>
            </div>
            {canDelete(comment) && (
              <button className="link-btn" onClick={() => onDelete(comment)}>
                Obriši
              </button>
            )}
          </div>
          <h4>{comment.title}</h4>
          <p className="comment-text">{comment.text}</p>
          {comment.image_url && (
            <img className="comment-image" src={imageUrl(comment.image_url)} alt="Slika ulova" />
          )}
        </article>
      ))}
    </section>
  )
}