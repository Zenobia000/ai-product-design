import { useId, type ComponentProps, type ReactNode } from "react";
import s from "./Field.module.css";

type FieldProps = { label: string; hint?: string | undefined; error?: string | null | undefined };

function Frame({ id, label, hint, error, children }: FieldProps & { id: string; children: ReactNode }) {
  return (
    <div className={s.field}>
      <label htmlFor={id}>{label}{hint && <small>{hint}</small>}</label>
      {children}
      {error && <p className={s.error} id={`${id}-error`}>{error}</p>}
    </div>
  );
}
const invalid = (id: string, error: FieldProps["error"]) => ({ "aria-invalid": error ? true : undefined, "aria-describedby": error ? `${id}-error` : undefined });

export function TextField({ label, hint, error, ...input }: FieldProps & Omit<ComponentProps<"input">, "id" | "className">) {
  const id = useId();
  return <Frame id={id} label={label} hint={hint} error={error}><input {...input} {...invalid(id, error)} id={id} className={s.input} /></Frame>;
}
export function TextArea({ label, hint, error, ...input }: FieldProps & Omit<ComponentProps<"textarea">, "id" | "className">) {
  const id = useId();
  return <Frame id={id} label={label} hint={hint} error={error}><textarea rows={3} {...input} {...invalid(id, error)} id={id} className={s.input} /></Frame>;
}
export function Select({ label, hint, error, ...input }: FieldProps & Omit<ComponentProps<"select">, "id" | "className">) {
  const id = useId();
  return <Frame id={id} label={label} hint={hint} error={error}><select {...input} {...invalid(id, error)} id={id} className={s.input} /></Frame>;
}

export type Option = { value: string; label: string; description?: string };
export type ChoiceProps = { legend: string; hideLegend?: boolean; multi?: boolean; options: Option[]; value: string[]; onChange(value: string[]): void };

/** 原生 radio／checkbox：方向鍵切換單選、空白鍵勾選。 */
export function Choice({ legend, hideLegend = false, multi = false, options, value, onChange }: ChoiceProps) {
  const name = useId();
  return (
    <fieldset className={s.choice}>
      <legend className={hideLegend ? "sr-only" : undefined}>{legend}</legend>
      {options.map((option) => (
        <label key={option.value} className={s.option}>
          <input type={multi ? "checkbox" : "radio"} name={name} value={option.value} checked={value.includes(option.value)}
            onChange={(e) => onChange(multi ? (e.target.checked ? [...value, option.value] : value.filter((v) => v !== option.value)) : [option.value])} />
          <span><b>{option.label}</b>{option.description && <small>{option.description}</small>}</span>
        </label>
      ))}
    </fieldset>
  );
}
