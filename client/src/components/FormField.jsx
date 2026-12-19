// Polje forme sa labelom i porukom o gresci. Upotreba:
//   <FormField label="Ime" name="first_name" form={form} errors={errors} onChange={onChange} />
export default function FormField({ label, name, type = 'text', form, errors, onChange, ...rest }) {
  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <input id={name} name={name} type={type} value={form[name]} onChange={onChange} {...rest} />
      {errors[name] && <span className="field-error">{errors[name]}</span>}
    </div>
  )
}