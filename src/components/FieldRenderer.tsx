import { FieldDefinition, ProvenanceStatus } from "../model/schema";
import { ProvenanceBadge } from "./ProvenanceBadge";

interface FieldRendererProps {
  field: FieldDefinition;
  value: string | number | null | undefined;
  onChange: (value: string) => void;
  provenance?: ProvenanceStatus;
  showGuidance?: boolean;
}

export function FieldRenderer({
  field,
  value,
  onChange,
  provenance = "entered",
  showGuidance = true,
}: FieldRendererProps) {
  const strVal = value === null || value === undefined ? "" : String(value);

  return (
    <div className="field-group">
      <div className="field-label-row">
        <label htmlFor={`field-${field.id}`}>
          {field.label}{" "}
          <span style={{ color: "var(--muted)", fontWeight: 400, fontSize: 10 }}>
            · {field.neededBy}
          </span>
        </label>
        <ProvenanceBadge status={provenance} />
      </div>

      {field.type === "select" && field.controlledVocab ? (
        <select
          id={`field-${field.id}`}
          value={strVal}
          onChange={(e) => onChange(e.target.value)}
        >
          <option value="">— Unresolved / Not set —</option>
          {field.controlledVocab.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      ) : field.type === "textarea" ? (
        <textarea
          id={`field-${field.id}`}
          rows={2}
          value={strVal}
          placeholder={field.example ? `e.g. ${field.example}` : undefined}
          onChange={(e) => onChange(e.target.value)}
        />
      ) : (
        <input
          id={`field-${field.id}`}
          type={field.type === "number" ? "number" : "text"}
          value={strVal}
          placeholder={field.example ? `e.g. ${field.example}` : undefined}
          onChange={(e) => onChange(e.target.value)}
        />
      )}

      {showGuidance && (
        <p className="field-help">
          {field.help}
          {field.requiredWhen ? ` (${field.requiredWhen})` : ""}
        </p>
      )}
    </div>
  );
}
