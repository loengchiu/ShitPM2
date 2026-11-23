import * as React from 'react';
import * as ReactJsxRuntime from 'react/jsx-runtime';
import * as ReactJsxDevRuntime from 'react/jsx-dev-runtime';
import * as ReactDOM from 'react-dom';
import * as ReactDOMClient from 'react-dom/client';
import * as antd from 'antd';
import zhCN from 'antd/locale/zh_CN';
import * as AntdIcons from '@ant-design/icons';
import dayjs from 'dayjs';
import 'dayjs/locale/zh-cn';
import * as echarts from 'echarts';
import * as sharedUi from '../../../templates/prototype/src/shared/ui/index.jsx';
import * as sharedCharts from '../../../templates/prototype/src/shared/charts/Chart.jsx';
import DetailList from '../../../templates/prototype/src/shared/ui/DetailList.jsx';
import PageFooter from '../../../templates/prototype/src/shared/ui/PageFooter.jsx';
import * as sharedContexts from '../../../templates/prototype/src/shared/ui/contexts.jsx';

dayjs.locale('zh-cn');

function wrapCjsModule(mod) {
  return { ...mod, __esModule: true };
}

window.__PROTO_RUNTIME__ = {
  react: wrapCjsModule(React),
  'react/jsx-runtime': wrapCjsModule(ReactJsxRuntime),
  'react/jsx-dev-runtime': wrapCjsModule(ReactJsxDevRuntime),
  'react-dom': wrapCjsModule(ReactDOM),
  'react-dom/client': wrapCjsModule(ReactDOMClient),
  antd: wrapCjsModule(antd),
  'antd/locale/zh_CN': { __esModule: true, default: zhCN },
  '@ant-design/icons': wrapCjsModule(AntdIcons),
  dayjs: Object.assign(dayjs, { __esModule: true, default: dayjs }),
  'dayjs/locale/zh-cn': { __esModule: true, default: 'zh-cn' },
  echarts: wrapCjsModule(echarts),
  sharedUi: wrapCjsModule(sharedUi),
  sharedCharts: wrapCjsModule(sharedCharts),
  sharedDetailList: { __esModule: true, default: DetailList },
  sharedPageFooter: { __esModule: true, default: PageFooter },
  sharedContexts: wrapCjsModule(sharedContexts),
};
