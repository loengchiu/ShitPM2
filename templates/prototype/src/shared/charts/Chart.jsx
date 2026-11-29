import { useEffect, useMemo, useRef } from 'react';
import * as echarts from 'echarts';
import { Empty, Spin } from 'antd';

// 图表色板与坐标轴只从视觉 token 派生，页面统一从 shared/ui 或本文件引用
export { chartPalette, chartAxis } from '../../theme/vben.js';

function safeSerialize(value) {
  try {
    return JSON.stringify(value, (_, item) => (typeof item === 'function' ? '__fn__' : item));
  } catch {
    return '';
  }
}

export function Chart({ option, height = 280, className = '', loading = false }) {
  const containerRef = useRef(null);
  const instanceRef = useRef(null);

  const optionSignature = useMemo(() => safeSerialize(option), [option]);
  const stableOption = useMemo(() => option, [optionSignature]);

  useEffect(() => {
    if (!containerRef.current || !stableOption) return undefined;
    if (!instanceRef.current) {
      instanceRef.current = echarts.init(containerRef.current);
    }
    instanceRef.current.setOption(stableOption, true);
    const onResize = () => {
      if (instanceRef.current) instanceRef.current.resize();
    };
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('resize', onResize);
    };
  }, [stableOption]);

  useEffect(() => {
    return () => {
      if (instanceRef.current) {
        instanceRef.current.dispose();
        instanceRef.current = null;
      }
    };
  }, []);

  if (!stableOption) {
    return (
      <div className={className} style={{ height, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无图表数据" />
      </div>
    );
  }

  return (
    <Spin spinning={loading}>
      <div
        ref={containerRef}
        role="img"
        aria-label="图表"
        className={className}
        style={{ width: '100%', height }}
      />
    </Spin>
  );
}

export default Chart;
