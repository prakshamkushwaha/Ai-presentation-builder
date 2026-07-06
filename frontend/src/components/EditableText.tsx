import type { JSX } from "react";

interface EditableTextProps {
  value: string;
  onCommit: (value: string) => void;
  className?: string;
  tag?: keyof JSX.IntrinsicElements;
  editable: boolean;
}

export function EditableText({
  value,
  onCommit,
  className,
  tag = "div",
  editable,
}: EditableTextProps) {
  const Tag = tag as any;
  return (
    <Tag
      className={className}
      contentEditable={editable}
      suppressContentEditableWarning
      onBlur={(e: React.FocusEvent<HTMLElement>) => {
        if (editable) onCommit(e.currentTarget.innerText.trim());
      }}
    >
      {value}
    </Tag>
  );
}
