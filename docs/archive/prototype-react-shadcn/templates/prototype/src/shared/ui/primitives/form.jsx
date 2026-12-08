import {
  cloneElement,
  createContext,
  forwardRef,
  isValidElement,
  useCallback,
  useContext,
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
} from 'react';
import { Button } from './button.jsx';
import { Input as RawInput } from './input.jsx';
import { Textarea as RawTextarea } from './textarea.jsx';
import { Select as RawSelect, SelectContent, SelectItem, SelectTrigger, SelectValue } from './select.jsx';
import { Switch as RawSwitch } from './switch.jsx';
import { Checkbox as RawCheckbox } from './checkbox.jsx';
import { RadioGroup, RadioGroupItem } from './radio-group.jsx';
import { Label } from './label.jsx';
import { cn } from '../lib/utils.js';

const FormContext = createContext(null);
const ItemContext = createContext(null);

function setAtPath(target, path, value) {
  const keys = Array.isArray(path) ? path : String(path).split('.');
  let cursor = target;
  keys.forEach((key, index) => {
    if (index === keys.length - 1) cursor[key] = value;
    else {
      if (!cursor[key] || typeof cursor[key] !== 'object') cursor[key] = {};
      cursor = cursor[key];
    }
  });
}

function getAtPath(source, path) {
  const keys = Array.isArray(path) ? path : String(path).split('.');
  return keys.reduce((acc, key) => (acc == null ? undefined : acc[key]), source);
}

function cloneDeep(value) {
  if (Array.isArray(value)) return value.map(cloneDeep);
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, cloneDeep(v)]));
  }
  return value;
}

function createFormStore(initialValues) {
  let values = cloneDeep(initialValues || {});
  let errors = {};
  const rulesByName = {};
  const listeners = new Set();
  const emit = () => listeners.forEach((fn) => fn());

  return {
    subscribe(fn) {
      listeners.add(fn);
      return () => listeners.delete(fn);
    },
    getValue(name) {
      return getAtPath(values, name);
    },
    getValues() {
      return cloneDeep(values);
    },
    setValue(name, value) {
      values = cloneDeep(values);
      setAtPath(values, name, value);
      if (errors[name]) {
        const next = { ...errors };
        delete next[name];
        errors = next;
      }
      emit();
    },
    setValues(next) {
      values = { ...cloneDeep(values), ...cloneDeep(next) };
      emit();
    },
    reset() {
      values = cloneDeep(initialValues || {});
      errors = {};
      emit();
    },
    getError(name) {
      return errors[name];
    },
    getErrors() {
      return { ...errors };
    },
    registerRules(name, rules) {
      if (name !== undefined && rules) rulesByName[name] = rules;
    },
    validateAll() {
      const next = {};
      for (const [name, rules] of Object.entries(rulesByName)) {
        const message = validateValue(getAtPath(values, name), rules);
        if (message) next[name] = message;
      }
      errors = next;
      emit();
      return next;
    },
    setErrors(next) {
      errors = next || {};
      emit();
    },
  };
}

function normalizeRules(rules) {
  if (!rules) return [];
  return (Array.isArray(rules) ? rules : [rules]).filter(Boolean);
}

function validateValue(value, rules) {
  const list = normalizeRules(rules);
  for (const rule of list) {
    if (rule.required) {
      const empty =
        value === undefined ||
        value === null ||
        value === '' ||
        (Array.isArray(value) && value.length === 0);
      if (empty) return rule.message || '此项为必填';
    }
    if (value === undefined || value === null || value === '') continue;
    if (rule.pattern && !rule.pattern.value.test(String(value))) {
      return rule.message || '格式不正确';
    }
    if (rule.min !== undefined && String(value).length < rule.min) {
      return rule.message || `至少 ${rule.min} 个字符`;
    }
    if (rule.max !== undefined && String(value).length > rule.max) {
      return rule.message || `最多 ${rule.max} 个字符`;
    }
  }
  return undefined;
}

const FORM_DEFAULT_VALUES = {};

function useFormInstance(initialValues) {
  const storeRef = useRef(null);
  if (!storeRef.current) storeRef.current = createFormStore(initialValues);
  const store = storeRef.current;
  const [, forceRender] = useState(0);

  useEffect(() => store.subscribe(() => forceRender((n) => n + 1)), [store]);

  const api = useMemo(
    () => ({
      getFieldsValue: (all) => {
        const values = store.getValues();
        return all ? values : values;
      },
      getFieldValue: (name) => store.getValue(name),
      setFieldsValue: (next) => store.setValues(next),
      resetFields: () => store.reset(),
      validateFields: async () => {
        const errors = store.getErrors();
        const first = Object.values(errors)[0];
        if (first) throw new Error(first);
        return store.getValues();
      },
      submit: async () => store.getValues(),
    }),
    [store],
  );

  return [api, store];
}

function FormRoot({ form, layout = 'horizontal', initialValues, onFinish, onFinishFailed, className, children, ...rest }) {
  const mergedInitial = { ...(initialValues || FORM_DEFAULT_VALUES), ...(form?.__initialValues || {}) };
  const [instance, store] = useFormInstance(mergedInitial);
  useEffect(() => {
    if (form) form.__store = store;
  }, [form, store]);
  const formApi = form || instance;
  const [submitting, setSubmitting] = useState(false);

  const contextValue = useMemo(
    () => ({
      layout,
      store,
      form: formApi,
      submitting,
      initialDefaults: mergedInitial,
    }),
    [layout, store, formApi, submitting, mergedInitial],
  );

  const handleSubmit = async (event) => {
    event.preventDefault();
    const errors = store.validateAll();
    if (Object.keys(errors).length > 0) {
      onFinishFailed?.({ errorFields: errors });
      return;
    }
    setSubmitting(true);
    try {
      const values = store.getValues();
      await onFinish?.(values);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <FormContext.Provider value={contextValue}>
      <form
        className={cn(layout === 'vertical' ? 'flex flex-col gap-4' : 'flex flex-wrap items-start gap-4', className)}
        onSubmit={onFinish ? handleSubmit : undefined}
        noValidate
        {...rest}
      >
        {typeof children === 'function' ? children(formApi) : children}
      </form>
    </FormContext.Provider>
  );
}

function FormItem({
  name,
  label,
  field,
  rules,
  valuePropName = 'value',
  noStyle,
  className,
  children,
  extra,
}) {
  const ctx = useContext(FormContext);
  const store = ctx?.store;
  const autoId = useId().replace(/[:]/g, '');
  const fieldId = `field-${name || autoId}`;
  const fieldName = field !== undefined && field !== null ? String(field) : typeof label === 'string' ? label : '';
  const errorId = `${fieldId}-error`;
  const [localError, setLocalError] = useState(undefined);

  const initialDefault = ctx?.initialDefaults && name !== undefined ? getAtPath(ctx.initialDefaults, name) : undefined;
  const value = store && name !== undefined ? store.getValue(name) ?? initialDefault : undefined;
  const error = localError ?? (store && name !== undefined ? store.getError(name) : undefined);

  useEffect(() => {
    if (store && name !== undefined) store.registerRules(name, rules);
  }, [store, name, rules]);

  const onChange = useCallback(
    (next) => {
      if (!store || name === undefined) return;
      store.setValue(name, next);
      const nextError = validateValue(next, rules);
      setLocalError(nextError);
    },
    [store, name, rules],
  );

  if (noStyle) {
    return isValidElement(children)
      ? cloneWithField(children, { fieldName, value, onChange, error, fieldId, errorId })
      : children;
  }

  const control = isValidElement(children)
    ? cloneWithField(children, { fieldName, value, onChange, error, fieldId, errorId, valuePropName })
    : children;

  return (
    <div className={cn(ctx?.layout === 'vertical' ? 'flex flex-col gap-1.5' : 'flex items-center gap-3', className)}>
      {label !== undefined ? (
        <Label htmlFor={fieldId} className="text-[13px] font-medium text-muted-foreground">
          <span data-field={fieldName}>{label}</span>
        </Label>
      ) : null}
      <div className={cn('min-w-0', ctx?.layout === 'vertical' ? 'w-full' : 'flex-1')}>
        <div className="proto-field-control" data-field={fieldName}>
          {control}
        </div>
        {extra ? <div className="mt-1 text-[12px] text-muted-foreground">{extra}</div> : null}
        {error ? (
          <p id={errorId} className="mt-1 text-[12px] text-destructive" role="alert">
            {error}
          </p>
        ) : null}
      </div>
    </div>
  );
}

function cloneWithField(child, { fieldName, value, onChange, error, fieldId, errorId, valuePropName = 'value' }) {
  const type = child.type;
  const props = { ...child.props };

  if (type === RawSelect) {
    return (
      <RawSelect value={value === undefined ? undefined : String(value)} onValueChange={onChange}>
        {props.children}
      </RawSelect>
    );
  }

  const mapped = { ...props };
  if (valuePropName === 'checked' || type === RawSwitch || type === RawCheckbox) {
    mapped.checked = Boolean(value);
    mapped.onCheckedChange = onChange;
  } else if (type === RadioGroup || type?.displayName === 'RadioGroup') {
    mapped.value = value;
    mapped.onValueChange = onChange;
  } else {
    mapped[valuePropName] = value ?? '';
    if (type === RawInput || type === RawTextarea) mapped.onChange = (event) => onChange(event.target.value);
    else mapped.onChange = onChange;
  }
  mapped.id = mapped.id || fieldId;
  if (error) {
    mapped['aria-invalid'] = true;
    mapped['aria-describedby'] = errorId;
  }
  return isValidElement(child) ? cloneElement(child, mapped) : child;
}

function FormGrid({ span = 24, xs, sm, md, lg, children, className, ...rest }) {
  const base = md || sm || xs || span || 24;
  const width = `${Math.min(24, Math.max(1, Number(base) || 24)) / 24 * 100}%`;
  return (
    <div style={{ width }} className={cn('min-w-0 px-2', className)} {...rest}>
      {children}
    </div>
  );
}

function Row({ gutter = 0, children, className, ...rest }) {
  const gap = Array.isArray(gutter) ? gutter[0] : gutter;
  return (
    <div className={cn('-mx-2 flex flex-wrap', className)} style={{ rowGap: gap || undefined }} {...rest}>
      {children}
    </div>
  );
}

function Col(props) {
  return <FormGrid {...props} />;
}

function Steps({ current = 0, items = [], direction = 'horizontal', className }) {
  return (
    <ol className={cn('flex gap-4', direction === 'vertical' && 'flex-col', className)}>
      {items.map((item, index) => {
        const done = index < current;
        const active = index === current;
        return (
          <li key={item.title || index} className="flex min-w-0 flex-1 items-center gap-2">
            <span
              className={cn(
                'flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-[12px]',
                done || active ? 'border-primary bg-primary text-primary-foreground' : 'border-border text-muted-foreground',
              )}
            >
              {index + 1}
            </span>
            <div className="min-w-0">
              <div className={cn('truncate text-[13px]', active ? 'font-medium text-foreground' : 'text-muted-foreground')}>
                {item.title}
              </div>
              {item.description ? (
                <div className="truncate text-[12px] text-muted-foreground">{item.description}</div>
              ) : null}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

function InputNumber({ value, onChange, min, max, step = 1, className, ...rest }) {
  return (
    <RawInput
      type="number"
      min={min}
      max={max}
      step={step}
      value={value ?? ''}
      onChange={(event) => onChange?.(event.target.value === '' ? undefined : Number(event.target.value))}
      className={className}
      {...rest}
    />
  );
}

function DatePicker({ picker = 'date', value, onChange, className, ...rest }) {
  if (picker === 'month') {
    return (
      <RawInput
        type="month"
        value={value ?? ''}
        onChange={(event) => onChange?.(event.target.value)}
        className={className}
        {...rest}
      />
    );
  }
  if (picker === 'year') {
    return (
      <RawInput
        type="number"
        min="1970"
        max="2100"
        value={value ?? ''}
        onChange={(event) => onChange?.(event.target.value)}
        className={className}
        {...rest}
      />
    );
  }
  return (
    <RawInput
      type="date"
      value={value ?? ''}
      onChange={(event) => onChange?.(event.target.value)}
      className={className}
      {...rest}
    />
  );
}

function RangePicker({ picker = 'date', value = [], onChange, className }) {
  const [start, end] = value;
  return (
    <div className={cn('flex items-center gap-2', className)}>
      <DatePicker picker={picker} value={start} onChange={(next) => onChange?.([next, end])} />
      <span className="shrink-0 text-[12px] text-muted-foreground">至</span>
      <DatePicker picker={picker} value={end} onChange={(next) => onChange?.([start, next])} />
    </div>
  );
}

function RadioGroupControl({ options = [], value, onChange }) {
  return (
    <RadioGroup value={value} onValueChange={onChange}>
      {options.map((option) => (
        <label key={option.value} className="flex items-center gap-2 text-[13px]">
          <RadioGroupItem value={option.value} />
          {option.label}
        </label>
      ))}
    </RadioGroup>
  );
}

function SelectControl({ options = [], value, onChange, placeholder = '请选择' }) {
  return (
    <RawSelect value={value === undefined ? undefined : String(value)} onValueChange={onChange}>
      <SelectTrigger>
        <SelectValue placeholder={placeholder} />
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={String(option.value)}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </RawSelect>
  );
}

const RawTextareaAlias = (props) => <RawTextarea {...props} />;

export const Form = Object.assign(FormRoot, {
  Item: FormItem,
  useForm: (initialValues) => {
    const [instance, store] = useFormInstance(initialValues || {});
    instance.__initialValues = initialValues || {};
    instance.__store = store;
    instance.submit = async () => {
      const errors = store.validateAll();
      const first = Object.values(errors)[0];
      if (first) throw new Error(first);
      return store.getValues();
    };
    return [instance];
  },
  List: ({ children }) => children,
});

export const Input = Object.assign(forwardRef((props, ref) => <RawInput ref={ref} {...props} />), {
  TextArea: RawTextareaAlias,
});

export const Textarea = Object.assign(forwardRef((props, ref) => <RawTextarea ref={ref} {...props} />), {
  TextArea: RawTextareaAlias,
});

export {
  RawSelect as Select,
  InputNumber,
  DatePicker,
  RangePicker,
  Steps,
  Col,
  Row,
  RadioGroupControl as Radio,
  SelectControl,
  Button,
  RawSwitch as Switch,
  RawCheckbox as Checkbox,
};

Form.Radio = Object.assign(RadioGroupControl, {
  Group: RadioGroupControl,
});
Form.InputNumber = InputNumber;
Form.DatePicker = DatePicker;
Form.RangePicker = RangePicker;
Form.Row = Row;
Form.Col = Col;
Form.Steps = Steps;
Form.Switch = RawSwitch;
Form.Checkbox = RawCheckbox;

export default Form;
