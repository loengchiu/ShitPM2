import { useState } from 'react';
import { ActionBar, PageFooter, PageHeader, FormSection } from '../../shared/ui/index.jsx';
import { Button } from '../../shared/ui/primitives/button.jsx';
import { Form, Input, InputNumber, SelectControl, DatePicker, Steps, Radio } from '../../shared/ui/primitives/form.jsx';
import { Textarea } from '../../shared/ui/primitives/textarea.jsx';
import { Switch } from '../../shared/ui/primitives/switch.jsx';
import { Label } from '../../shared/ui/primitives/label.jsx';
import { useDirtyGuard, useFeedback, useShell } from '../../shared/ui/index.jsx';
import { assets } from '../../data/mock.js';

const assetOptions = assets.map((asset) => ({ value: asset.code, label: `${asset.code} ${asset.name}` }));

export default function StockApply() {
  const { navigate } = useShell();
  const { message } = useFeedback();
  const initialValues = { applicant: '黄晓琳', asset: '', count: 1, date: '2026-11-30', reason: '', urgent: false, contact: '', mode: 'normal' };
  const [form] = Form.useForm(initialValues);
  const [dirty, setDirty] = useState(false);
  useDirtyGuard(dirty);

  const markDirty = () => setDirty(true);

  return (
    <div className="mx-auto w-full max-w-5xl">
      <PageHeader title="出库申请" subtitle="提交资产出库申请，审批通过后办理出库" onBack={() => navigate('/stock/records')} />
      <Steps
        current={0}
        className="mb-4 rounded-xl border border-border bg-card px-4 py-3 shadow-sm"
        items={[{ title: '填写申请' }, { title: '主管审批' }, { title: '办理出库' }]}
      />
      <Form
        form={form}
        layout="vertical"
        initialValues={initialValues}
        onFinish={() => {
          setDirty(false);
          message.success('出库申请已提交');
          navigate('/stock/records');
        }}
        onValuesChange={markDirty}
      >
        <div className="flex flex-col gap-4">
          <FormSection title="申请信息">
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Form.Item name="applicant" label="申请人" rules={[{ required: true, message: '请填写申请人' }]}>
                <Input />
              </Form.Item>
              <Form.Item name="date" label="申请日期" rules={[{ required: true, message: '请选择申请日期' }]}>
                <DatePicker />
              </Form.Item>
              <Form.Item name="asset" label="出库资产" rules={[{ required: true, message: '请选择出库资产' }]}>
                <SelectControl options={assetOptions} placeholder="请选择资产" />
              </Form.Item>
              <Form.Item name="count" label="数量">
                <InputNumber min={1} max={99} />
              </Form.Item>
            </div>
          </FormSection>

          <FormSection title="用途与交接">
            <Form.Item name="reason" label="出库用途" rules={[{ required: true, message: '请填写出库用途' }]}>
              <Textarea rows={3} placeholder="说明资产用途与使用场景" />
            </Form.Item>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Form.Item name="urgent" label="加急处理" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="contact" label="接收人联系方式" rules={[{ pattern: { value: /^\d{11}$/, message: '请输入 11 位手机号' } }]}>
                <Input placeholder="用于出库通知" />
              </Form.Item>
            </div>
          </FormSection>

          <FormSection title="审批方式">
          <Form.Item name="mode" label="审批方式" rules={[{ required: true, message: '请选择审批方式' }]}>
              <Radio options={[{ value: 'normal', label: '常温审批' }, { value: 'fast', label: '快速审批' }]} />
            </Form.Item>
          </FormSection>
        </div>
        <ActionBar
          actions={[
            { label: '取消', onClick: () => navigate('/stock/records') },
            { label: '提交申请', primary: true, onClick: () => form.submit() },
          ]}
        />
      </Form>
      <PageFooter />
    </div>
  );
}
