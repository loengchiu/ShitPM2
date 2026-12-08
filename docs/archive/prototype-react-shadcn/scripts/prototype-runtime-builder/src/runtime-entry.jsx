// 运行时入口：把浏览器零构建需要的第三方包聚合成 window.__PROTO_RUNTIME__ 的模块表。
// 只保留第三方包；模板源码（src/shared/**）一律走真实文件加载，不在此打包。
import * as react from 'react';
import * as reactJsxRuntime from 'react/jsx-runtime';
import * as reactJsxDevRuntime from 'react/jsx-dev-runtime';
import * as reactDom from 'react-dom';
import * as reactDomClient from 'react-dom/client';

import * as radixAccordion from '@radix-ui/react-accordion';
import * as radixAlertDialog from '@radix-ui/react-alert-dialog';
import * as radixAspectRatio from '@radix-ui/react-aspect-ratio';
import * as radixAvatar from '@radix-ui/react-avatar';
import * as radixCheckbox from '@radix-ui/react-checkbox';
import * as radixCollapsible from '@radix-ui/react-collapsible';
import * as radixContextMenu from '@radix-ui/react-context-menu';
import * as radixDialog from '@radix-ui/react-dialog';
import * as radixDirection from '@radix-ui/react-direction';
import * as radixDropdownMenu from '@radix-ui/react-dropdown-menu';
import * as radixHoverCard from '@radix-ui/react-hover-card';
import * as radixLabel from '@radix-ui/react-label';
import * as radixMenubar from '@radix-ui/react-menubar';
import * as radixNavigationMenu from '@radix-ui/react-navigation-menu';
import * as radixPopover from '@radix-ui/react-popover';
import * as radixProgress from '@radix-ui/react-progress';
import * as radixRadioGroup from '@radix-ui/react-radio-group';
import * as radixScrollArea from '@radix-ui/react-scroll-area';
import * as radixSelect from '@radix-ui/react-select';
import * as radixSeparator from '@radix-ui/react-separator';
import * as radixSlider from '@radix-ui/react-slider';
import * as radixSlot from '@radix-ui/react-slot';
import * as radixSwitch from '@radix-ui/react-switch';
import * as radixTabs from '@radix-ui/react-tabs';
import * as radixToast from '@radix-ui/react-toast';
import * as radixToggle from '@radix-ui/react-toggle';
import * as radixToggleGroup from '@radix-ui/react-toggle-group';
import * as radixTooltip from '@radix-ui/react-tooltip';

import * as shadcnMessageScroller from '@shadcn/react/message-scroller';
import * as shadcnQuestionnaire from '@shadcn/react/questionnaire';
import * as cva from 'class-variance-authority';
import * as clsx from 'clsx';
import * as cmdk from 'cmdk';
import * as dateFns from 'date-fns';
import * as echarts from 'echarts';
import * as emblaCarouselReact from 'embla-carousel-react';
import * as inputOtp from 'input-otp';
import * as lucideReact from 'lucide-react';
import * as reactDayPicker from 'react-day-picker';
import * as resizable from 'react-resizable-panels';
import * as sonner from 'sonner';
import * as tailwindMerge from 'tailwind-merge';
import * as vaul from 'vaul';

// 统一补 __esModule，保证 Babel 编译后的 commonjs 互操作与 ESM 行为一致
const wrap = (mod) => ({ ...mod, __esModule: true });

window.__PROTO_RUNTIME__ = {
  react: wrap(react),
  'react/jsx-runtime': wrap(reactJsxRuntime),
  'react/jsx-dev-runtime': wrap(reactJsxDevRuntime),
  'react-dom': wrap(reactDom),
  'react-dom/client': wrap(reactDomClient),

  '@radix-ui/react-accordion': wrap(radixAccordion),
  '@radix-ui/react-alert-dialog': wrap(radixAlertDialog),
  '@radix-ui/react-aspect-ratio': wrap(radixAspectRatio),
  '@radix-ui/react-avatar': wrap(radixAvatar),
  '@radix-ui/react-checkbox': wrap(radixCheckbox),
  '@radix-ui/react-collapsible': wrap(radixCollapsible),
  '@radix-ui/react-context-menu': wrap(radixContextMenu),
  '@radix-ui/react-dialog': wrap(radixDialog),
  '@radix-ui/react-direction': wrap(radixDirection),
  '@radix-ui/react-dropdown-menu': wrap(radixDropdownMenu),
  '@radix-ui/react-hover-card': wrap(radixHoverCard),
  '@radix-ui/react-label': wrap(radixLabel),
  '@radix-ui/react-menubar': wrap(radixMenubar),
  '@radix-ui/react-navigation-menu': wrap(radixNavigationMenu),
  '@radix-ui/react-popover': wrap(radixPopover),
  '@radix-ui/react-progress': wrap(radixProgress),
  '@radix-ui/react-radio-group': wrap(radixRadioGroup),
  '@radix-ui/react-scroll-area': wrap(radixScrollArea),
  '@radix-ui/react-select': wrap(radixSelect),
  '@radix-ui/react-separator': wrap(radixSeparator),
  '@radix-ui/react-slider': wrap(radixSlider),
  '@radix-ui/react-slot': wrap(radixSlot),
  '@radix-ui/react-switch': wrap(radixSwitch),
  '@radix-ui/react-tabs': wrap(radixTabs),
  '@radix-ui/react-toast': wrap(radixToast),
  '@radix-ui/react-toggle': wrap(radixToggle),
  '@radix-ui/react-toggle-group': wrap(radixToggleGroup),
  '@radix-ui/react-tooltip': wrap(radixTooltip),

  '@shadcn/react/message-scroller': wrap(shadcnMessageScroller),
  '@shadcn/react/questionnaire': wrap(shadcnQuestionnaire),
  'class-variance-authority': wrap(cva),
  clsx: wrap(clsx),
  cmdk: wrap(cmdk),
  'date-fns': wrap(dateFns),
  echarts: wrap(echarts),
  'embla-carousel-react': wrap(emblaCarouselReact),
  'input-otp': wrap(inputOtp),
  'lucide-react': wrap(lucideReact),
  'react-day-picker': wrap(reactDayPicker),
  'react-resizable-panels': wrap(resizable),
  sonner: wrap(sonner),
  'tailwind-merge': wrap(tailwindMerge),
  vaul: wrap(vaul),
};
