import { useMemo, useState } from 'react';
import { Check, ChevronsUpDown } from 'lucide-react';
import { cn } from '../lib/utils.js';
import { Button } from './button.jsx';
import { Popover, PopoverContent, PopoverTrigger } from './popover.jsx';
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from './command.jsx';

export function Combobox({ options = [], value, onChange, placeholder = '请选择', emptyText = '无匹配项', className }) {
  const [open, setOpen] = useState(false);
  const current = useMemo(
    () => options.find((option) => (option.value ?? option) === value),
    [options, value],
  );
  const label = current ? current.label ?? current.value ?? current : placeholder;

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          role="combobox"
          aria-expanded={open}
          className={cn('w-full justify-between font-normal', !current && 'text-muted-foreground', className)}
          data-field={label}
        >
          <span className="truncate">{label}</span>
          <ChevronsUpDown size={14} className="shrink-0 text-muted-foreground" />
        </Button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-[var(--radix-popover-trigger-width)] p-0">
        <Command>
          <CommandInput placeholder="搜索" />
          <CommandList>
            <CommandEmpty>{emptyText}</CommandEmpty>
            <CommandGroup>
              {options.map((option) => {
                const optionValue = option.value ?? option;
                return (
                  <CommandItem
                    key={optionValue}
                    value={String(optionValue)}
                    onSelect={() => {
                      onChange?.(optionValue);
                      setOpen(false);
                    }}
                  >
                    <Check size={14} className={cn('mr-2', value === optionValue ? 'opacity-100' : 'opacity-0')} />
                    {option.label ?? optionValue}
                  </CommandItem>
                );
              })}
            </CommandGroup>
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  );
}

export default Combobox;
