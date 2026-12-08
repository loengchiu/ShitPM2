import { useId, useState } from 'react';
import { FileText, Paperclip, X } from 'lucide-react';
import { cn } from '../lib/utils.js';
import { Button } from './button.jsx';

export function Upload({
  value = [],
  onChange,
  accept,
  multiple = true,
  disabled = false,
  title = '选择文件',
  description = '仅做原型演示，不会真实上传',
  className,
}) {
  const inputId = useId();
  const [files, setFiles] = useState(value);

  const update = (next) => {
    setFiles(next);
    if (typeof onChange === 'function') onChange(next);
  };

  const handlePick = (event) => {
    const picked = Array.from(event.target.files || []).map((file) => ({
      id: `${file.name}-${file.size}-${file.lastModified}`,
      name: file.name,
      size: file.size,
    }));
    update(multiple ? files.concat(picked) : picked);
    event.target.value = '';
  };

  return (
    <div className={cn('flex flex-col gap-3', className)}>
      <label
        htmlFor={inputId}
        className={cn(
          'flex cursor-pointer flex-col items-center justify-center gap-1.5 rounded-lg border border-dashed border-border bg-muted/30 px-6 py-8 text-center transition-colors hover:border-ring',
          disabled && 'pointer-events-none opacity-50',
        )}
      >
        <Paperclip size={20} className="text-muted-foreground" />
        <span className="text-[13px] font-medium">{title}</span>
        <span className="text-[12px] text-muted-foreground">{description}</span>
        <input
          id={inputId}
          type="file"
          accept={accept}
          multiple={multiple}
          disabled={disabled}
          className="sr-only"
          onChange={handlePick}
        />
      </label>
      {files.length > 0 ? (
        <ul className="flex flex-col gap-1.5">
          {files.map((file) => (
            <li key={file.id} className="flex items-center gap-2 rounded-md border border-border px-3 py-2">
              <FileText size={15} className="shrink-0 text-muted-foreground" />
              <span className="min-w-0 flex-1 truncate text-[13px]" data-field={file.name}>
                {file.name}
              </span>
              <Button
                type="button"
                variant="ghost"
                size="icon"
                aria-label={`移除 ${file.name}`}
                data-operation="移除附件"
                onClick={() => update(files.filter((item) => item.id !== file.id))}
              >
                <X size={14} />
              </Button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

export default Upload;
