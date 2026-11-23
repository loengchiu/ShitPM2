import { useEffect, useMemo, useRef } from 'react';
import * as echarts from 'echarts';
import { Button, Empty, Result, Spin } from 'antd';
import { useDataState } from '../ui/contexts.jsx';

export const chartPalette = ['#1677ff', '#52c41a', '#faad14', '#ff4d4f', '#13c2c2', '#722ed1'];

export const chartAxis = {
  axisLine: { lineStyle: { color: '#d9d9d9' } },
  axisTick: { lineStyle: { color: '#d9d9d9' } },
  axisLabel: { color: 'rgba(0, 0, 0, 0.45)' },
  splitLine: { lineStyle: { color: '#f0f0f0' } },
};

function safeSerialize(value) {
  try {
    return JSON.stringify(value, (_, item) => (typeof item === 'function' ? '__fn__' : item));
  } catch {
    return '';
  }
}

export function Chart({ option, height = 280, className = '', stateful = true }) {
  const containerRef = useRef(null);
  const instanceRef = useRef(null);
  const { state: dataState, onRetry } = useDataState();

  const optionSignature = useMemo(() => safeSerialize(option), [option]);
  const stableOption = useMemo(() => option, [optionSignature]);

  const effectiveState = stateful ? dataState : 'normal';

  useEffect(() => {
    if (effectiveState !== 'normal' && effectiveState !== 'loading') {
      if (instanceRef.current) {
        instanceRef.current.dispose();
        instanceRef.current = null;
      }
      return undefined;
    }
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
  }, [stableOption, effectiveState]);

  useEffect(() => {
    return () => {
      if (instanceRef.current) {
        instanceRef.current.dispose();
        instanceRef.current = null;
      }
    };
  }, []);

  if (effectiveState === 'empty') {
    return (
      <div className={className} style={{ height, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无图表数据" />
      </div>
    );
  }

  if (effectiveState === 'error') {
    return (
      <div className={className} style={{ minHeight: height, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Result
          status="error"
          title="图表加载失败"
          extra={
            <Button size="small" data-ignore-anchor="true" onClick={onRetry}>
              重新加载
            </Button>
          }
        />
      </div>
    );
  }

  return (
    <Spin spinning={effectiveState === 'loading'}>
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
