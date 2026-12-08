// 组件索引：68 件基础件 + 17 业务组件 + 5 hook + 7 helper = 97 条。
// 仅供 skill / review / 生成器读取，业务页面不得 import 本文件。
export const UI_MANIFEST = [
  {
    "name": "Accordion",
    "kind": "primitive",
    "path": "primitives/accordion.jsx",
    "inBarrel": false,
    "用途": "accordion 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className",
      "AccordionItem",
      "AccordionTrigger",
      "AccordionContent"
    ]
  },
  {
    "name": "Alert",
    "kind": "primitive",
    "path": "primitives/alert.jsx",
    "inBarrel": false,
    "用途": "alert 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className",
      "AlertTitle",
      "AlertDescription"
    ]
  },
  {
    "name": "AlertDialog",
    "kind": "primitive",
    "path": "primitives/alert-dialog.jsx",
    "inBarrel": false,
    "用途": "alert-dialog 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className",
      "AlertDialogContent"
    ]
  },
  {
    "name": "AspectRatio",
    "kind": "primitive",
    "path": "primitives/aspect-ratio.jsx",
    "inBarrel": false,
    "用途": "aspect-ratio 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Attachment",
    "kind": "primitive",
    "path": "primitives/attachment.jsx",
    "inBarrel": false,
    "用途": "attachment 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Avatar",
    "kind": "primitive",
    "path": "primitives/avatar.jsx",
    "inBarrel": false,
    "用途": "avatar 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className",
      "AvatarFallback"
    ]
  },
  {
    "name": "Badge",
    "kind": "primitive",
    "path": "primitives/badge.jsx",
    "inBarrel": true,
    "用途": "badge 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Breadcrumb",
    "kind": "primitive",
    "path": "primitives/breadcrumb.jsx",
    "inBarrel": false,
    "用途": "breadcrumb 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Bubble",
    "kind": "primitive",
    "path": "primitives/bubble.jsx",
    "inBarrel": false,
    "用途": "bubble 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Button",
    "kind": "primitive",
    "path": "primitives/button.jsx",
    "inBarrel": true,
    "用途": "button 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "ButtonGroup",
    "kind": "primitive",
    "path": "primitives/button-group.jsx",
    "inBarrel": false,
    "用途": "button-group 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Calendar",
    "kind": "primitive",
    "path": "primitives/calendar.jsx",
    "inBarrel": false,
    "用途": "calendar 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Card",
    "kind": "primitive",
    "path": "primitives/card.jsx",
    "inBarrel": true,
    "用途": "card 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className",
      "CardHeader",
      "CardTitle",
      "CardContent"
    ]
  },
  {
    "name": "Carousel",
    "kind": "primitive",
    "path": "primitives/carousel.jsx",
    "inBarrel": false,
    "用途": "carousel 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Chart",
    "kind": "primitive",
    "path": "primitives/chart.jsx",
    "inBarrel": false,
    "用途": "chart 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Checkbox",
    "kind": "primitive",
    "path": "primitives/checkbox.jsx",
    "inBarrel": false,
    "用途": "checkbox 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "CodeBlock",
    "kind": "primitive",
    "path": "primitives/code-block.jsx",
    "inBarrel": false,
    "用途": "code-block 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Collapsible",
    "kind": "primitive",
    "path": "primitives/collapsible.jsx",
    "inBarrel": false,
    "用途": "collapsible 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Combobox",
    "kind": "primitive",
    "path": "primitives/combobox.jsx",
    "inBarrel": false,
    "用途": "combobox 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Command",
    "kind": "primitive",
    "path": "primitives/command.jsx",
    "inBarrel": false,
    "用途": "command 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "ContextMenu",
    "kind": "primitive",
    "path": "primitives/context-menu.jsx",
    "inBarrel": false,
    "用途": "context-menu 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Dialog",
    "kind": "primitive",
    "path": "primitives/dialog.jsx",
    "inBarrel": true,
    "用途": "dialog 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Direction",
    "kind": "primitive",
    "path": "primitives/direction.jsx",
    "inBarrel": false,
    "用途": "direction 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "DirectionProvider"
    ]
  },
  {
    "name": "Drawer",
    "kind": "primitive",
    "path": "primitives/drawer.jsx",
    "inBarrel": false,
    "用途": "drawer 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "DropdownMenu",
    "kind": "primitive",
    "path": "primitives/dropdown-menu.jsx",
    "inBarrel": false,
    "用途": "dropdown-menu 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Empty",
    "kind": "primitive",
    "path": "primitives/empty.jsx",
    "inBarrel": false,
    "用途": "empty 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Field",
    "kind": "primitive",
    "path": "primitives/field.jsx",
    "inBarrel": false,
    "用途": "field 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Form",
    "kind": "primitive",
    "path": "primitives/form.jsx",
    "inBarrel": false,
    "用途": "form 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "HoverCard",
    "kind": "primitive",
    "path": "primitives/hover-card.jsx",
    "inBarrel": false,
    "用途": "hover-card 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Input",
    "kind": "primitive",
    "path": "primitives/input.jsx",
    "inBarrel": true,
    "用途": "input 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "InputGroup",
    "kind": "primitive",
    "path": "primitives/input-group.jsx",
    "inBarrel": false,
    "用途": "input-group 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "InputOtp",
    "kind": "primitive",
    "path": "primitives/input-otp.jsx",
    "inBarrel": false,
    "用途": "input-otp 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "InputOTP"
    ]
  },
  {
    "name": "Item",
    "kind": "primitive",
    "path": "primitives/item.jsx",
    "inBarrel": false,
    "用途": "item 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Kbd",
    "kind": "primitive",
    "path": "primitives/kbd.jsx",
    "inBarrel": false,
    "用途": "kbd 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Label",
    "kind": "primitive",
    "path": "primitives/label.jsx",
    "inBarrel": true,
    "用途": "label 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Marker",
    "kind": "primitive",
    "path": "primitives/marker.jsx",
    "inBarrel": false,
    "用途": "marker 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Menubar",
    "kind": "primitive",
    "path": "primitives/menubar.jsx",
    "inBarrel": false,
    "用途": "menubar 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Message",
    "kind": "primitive",
    "path": "primitives/message.jsx",
    "inBarrel": false,
    "用途": "message 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "MessageScroller",
    "kind": "primitive",
    "path": "primitives/message-scroller.jsx",
    "inBarrel": false,
    "用途": "message-scroller 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "NativeSelect",
    "kind": "primitive",
    "path": "primitives/native-select.jsx",
    "inBarrel": false,
    "用途": "native-select 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "NavigationMenu",
    "kind": "primitive",
    "path": "primitives/navigation-menu.jsx",
    "inBarrel": false,
    "用途": "navigation-menu 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Pagination",
    "kind": "primitive",
    "path": "primitives/pagination.jsx",
    "inBarrel": false,
    "用途": "pagination 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Popover",
    "kind": "primitive",
    "path": "primitives/popover.jsx",
    "inBarrel": false,
    "用途": "popover 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Progress",
    "kind": "primitive",
    "path": "primitives/progress.jsx",
    "inBarrel": false,
    "用途": "progress 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Questionnaire",
    "kind": "primitive",
    "path": "primitives/questionnaire.jsx",
    "inBarrel": false,
    "用途": "questionnaire 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "RadioGroup",
    "kind": "primitive",
    "path": "primitives/radio-group.jsx",
    "inBarrel": false,
    "用途": "radio-group 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Resizable",
    "kind": "primitive",
    "path": "primitives/resizable.jsx",
    "inBarrel": false,
    "用途": "resizable 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "ResizablePanelGroup",
      "ResizableHandle"
    ]
  },
  {
    "name": "Result",
    "kind": "primitive",
    "path": "primitives/result.jsx",
    "inBarrel": false,
    "用途": "result 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "ScrollArea",
    "kind": "primitive",
    "path": "primitives/scroll-area.jsx",
    "inBarrel": false,
    "用途": "scroll-area 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Select",
    "kind": "primitive",
    "path": "primitives/select.jsx",
    "inBarrel": true,
    "用途": "select 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Separator",
    "kind": "primitive",
    "path": "primitives/separator.jsx",
    "inBarrel": false,
    "用途": "separator 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Sheet",
    "kind": "primitive",
    "path": "primitives/sheet.jsx",
    "inBarrel": false,
    "用途": "sheet 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Sidebar",
    "kind": "primitive",
    "path": "primitives/sidebar.jsx",
    "inBarrel": false,
    "用途": "sidebar 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Skeleton",
    "kind": "primitive",
    "path": "primitives/skeleton.jsx",
    "inBarrel": false,
    "用途": "skeleton 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Slider",
    "kind": "primitive",
    "path": "primitives/slider.jsx",
    "inBarrel": false,
    "用途": "slider 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Sonner",
    "kind": "primitive",
    "path": "primitives/sonner.jsx",
    "inBarrel": false,
    "用途": "sonner 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "Toaster"
    ]
  },
  {
    "name": "Spinner",
    "kind": "primitive",
    "path": "primitives/spinner.jsx",
    "inBarrel": false,
    "用途": "spinner 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Switch",
    "kind": "primitive",
    "path": "primitives/switch.jsx",
    "inBarrel": false,
    "用途": "switch 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Table",
    "kind": "primitive",
    "path": "primitives/table.jsx",
    "inBarrel": true,
    "用途": "table 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Tabs",
    "kind": "primitive",
    "path": "primitives/tabs.jsx",
    "inBarrel": true,
    "用途": "tabs 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Textarea",
    "kind": "primitive",
    "path": "primitives/textarea.jsx",
    "inBarrel": false,
    "用途": "textarea 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Toast",
    "kind": "primitive",
    "path": "primitives/toast.jsx",
    "inBarrel": false,
    "用途": "toast 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Toaster",
    "kind": "primitive",
    "path": "primitives/toaster.jsx",
    "inBarrel": false,
    "用途": "toaster 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Toggle",
    "kind": "primitive",
    "path": "primitives/toggle.jsx",
    "inBarrel": false,
    "用途": "toggle 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "ToggleGroup",
    "kind": "primitive",
    "path": "primitives/toggle-group.jsx",
    "inBarrel": false,
    "用途": "toggle-group 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Tooltip",
    "kind": "primitive",
    "path": "primitives/tooltip.jsx",
    "inBarrel": true,
    "用途": "tooltip 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Trace",
    "kind": "primitive",
    "path": "primitives/trace.jsx",
    "inBarrel": false,
    "用途": "trace 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "Upload",
    "kind": "primitive",
    "path": "primitives/upload.jsx",
    "inBarrel": false,
    "用途": "upload 基础控件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "className"
    ]
  },
  {
    "name": "PageHeader",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "prefix",
      "title",
      "subtitle",
      "onBack",
      "actions"
    ]
  },
  {
    "name": "SectionCard",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "title",
      "count",
      "extra",
      "loading"
    ]
  },
  {
    "name": "MetricCard",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "title",
      "value",
      "suffix",
      "trend",
      "trendLabel",
      "icon"
    ]
  },
  {
    "name": "Toolbar",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "children",
      "actions",
      "onSearch",
      "onReset",
      "title"
    ]
  },
  {
    "name": "QueryCard",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "form",
      "items",
      "children",
      "defaultCollapsed",
      "visibleCount",
      "title"
    ]
  },
  {
    "name": "DataTable",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "columns",
      "dataSource",
      "rowKey",
      "pagination",
      "rowSelection",
      "scroll"
    ]
  },
  {
    "name": "DetailList",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "title",
      "extra",
      "items",
      "variant",
      "column",
      "card",
      "emptyDisplay",
      "emptyText"
    ]
  },
  {
    "name": "StatusTag",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "flow",
      "state",
      "status",
      "text",
      "color"
    ]
  },
  {
    "name": "FlowActions",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "flow",
      "record",
      "statusKey",
      "onAction",
      "handlers",
      "showWhenDisallowed"
    ]
  },
  {
    "name": "BatchBar",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "selectedCount",
      "onClear",
      "actions"
    ]
  },
  {
    "name": "RowActions",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "items",
      "maxVisible"
    ]
  },
  {
    "name": "IconButton",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "icon",
      "danger",
      "loading",
      "disabled",
      "ariaLabel",
      "operation"
    ]
  },
  {
    "name": "FormSection",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "title",
      "extra",
      "card",
      "children"
    ]
  },
  {
    "name": "ActionBar",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "actions",
      "children",
      "footer"
    ]
  },
  {
    "name": "SplitWorkbench",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "详情页"
    ],
    "props": [
      "main",
      "side",
      "mainSize",
      "minMainSize",
      "minSideSize",
      "stackAt",
      "gap",
      "className"
    ]
  },
  {
    "name": "EmptyState",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "icon",
      "title",
      "description",
      "action",
      "compact"
    ]
  },
  {
    "name": "PageFooter",
    "kind": "business",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "业务组件",
    "适用页型": [
      "全部"
    ],
    "props": [
      "text"
    ]
  },
  {
    "name": "useRole",
    "kind": "hook",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "hook",
    "适用页型": [
      "全部"
    ],
    "props": [
      "args"
    ]
  },
  {
    "name": "useShell",
    "kind": "hook",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "hook",
    "适用页型": [
      "全部"
    ],
    "props": [
      "args"
    ]
  },
  {
    "name": "useFeedback",
    "kind": "hook",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "hook",
    "适用页型": [
      "全部"
    ],
    "props": [
      "args"
    ]
  },
  {
    "name": "useDirtyGuard",
    "kind": "hook",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "hook",
    "适用页型": [
      "全部"
    ],
    "props": [
      "args"
    ]
  },
  {
    "name": "useWorkflows",
    "kind": "hook",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "hook",
    "适用页型": [
      "全部"
    ],
    "props": [
      "args"
    ]
  },
  {
    "name": "RoleContext",
    "kind": "helper",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "WorkflowContext",
    "kind": "helper",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "ShellContext",
    "kind": "helper",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "Chart",
    "kind": "helper",
    "path": "primitives/chart.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "chartPalette",
    "kind": "helper",
    "path": "primitives/chart.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "chartAxis",
    "kind": "helper",
    "path": "primitives/chart.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  },
  {
    "name": "confirmDanger",
    "kind": "helper",
    "path": "index.jsx",
    "inBarrel": true,
    "用途": "helper",
    "适用页型": [
      "全部"
    ],
    "props": []
  }
];

export default UI_MANIFEST;
