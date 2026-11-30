import { useState } from 'react';
import { ActionBar, PageFooter, PageHeader, FormSection } from '../../shared/ui/index.jsx';
import { Form, Input, InputNumber, SelectControl, DatePicker, Radio } from '../../shared/ui/primitives/form.jsx';
import { Switch } from '../../shared/ui/primitives/switch.jsx';
import { Textarea } from '../../shared/ui/primitives/textarea.jsx';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../shared/ui/primitives/tabs.jsx';
import { useDirtyGuard, useFeedback } from '../../shared/ui/index.jsx';

const AREA_OPTIONS = ['松山湖服务区', '南宁东服务区', '钦州服务区', '北海服务区'].map((area) => ({ value: area, label: area }));

export default function RuleForm() {
  const { message } = useFeedback();
  const initialValues = {
    name: '场地租金计费规则',
    area: '松山湖服务区',
    mode: 'area',
    unitPrice: 68,
    base: 120,
    start: '2026-12-01',
    enabled: true,
    note: '按营业面积计费，每季度复核一次。',
  };
  const [form] = Form.useForm(initialValues);
  const [dirty, setDirty] = useState(false);
  useDirtyGuard(dirty);

  return (
    <div className="mx-auto w-full max-w-5xl">
      <PageHeader title="计费规则配置" subtitle="维护服务区计费规则，保存后对新生效账单生效" />
      <Form form={form} layout="vertical" initialValues={initialValues} onValuesChange={() => setDirty(true)}>
        <Tabs defaultValue="base">
          <TabsList className="mb-4">
            <TabsTrigger value="base">基础信息</TabsTrigger>
            <TabsTrigger value="price">计费参数</TabsTrigger>
            <TabsTrigger value="scope">适用范围</TabsTrigger>
          </TabsList>

          <TabsContent value="base">
            <FormSection title="基础信息">
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <Form.Item name="name" label="规则名称" rules={[{ required: true, message: '请填写规则名称' }, { max: 40, message: '最多 40 个字符' }]}>
                  <Input />
                </Form.Item>
                <Form.Item name="area" label="所属服务区" rules={[{ required: true, message: '请选择服务区' }]}>
                  <SelectControl options={AREA_OPTIONS} />
                </Form.Item>
                <Form.Item name="start" label="生效日期" rules={[{ required: true, message: '请选择生效日期' }]}>
                  <DatePicker />
                </Form.Item>
                <Form.Item name="enabled" label="启用状态" valuePropName="checked">
                  <Switch />
                </Form.Item>
              </div>
            </FormSection>
          </TabsContent>

          <TabsContent value="price">
            <FormSection title="计费参数">
              <Form.Item name="mode" label="计费方式" rules={[{ required: true, message: '请选择计费方式' }]}>
                <Radio options={[{ value: 'area', label: '按面积' }, { value: 'revenue', label: '按营业额比例' }]} />
              </Form.Item>
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <Form.Item name="unitPrice" label="单价（元）" rules={[{ required: true, message: '请填写单价' }]}>
                  <InputNumber min={0} max={9999} />
                </Form.Item>
                <Form.Item name="base" label="计费基数" rules={[{ required: true, message: '请填写计费基数' }]}>
                  <InputNumber min={1} max={10000} />
                </Form.Item>
              </div>
              <Form.Item name="note" label="规则说明">
                <Textarea rows={3} />
              </Form.Item>
            </FormSection>
          </TabsContent>

          <TabsContent value="scope">
            <FormSection title="适用范围">
              <div className="flex flex-col gap-3 text-[13px]">
                <p className="text-muted-foreground">规则保存后按服务区与账期生成账单，已确认账单不受影响。</p>
                <div className="rounded-lg border border-border bg-muted/30 px-4 py-3">
                  <div className="text-[13px] font-medium">2026-12 起</div>
                  <div className="text-[12px] text-muted-foreground">跨服务区复用需复制规则后单独维护</div>
                </div>
              </div>
            </FormSection>
          </TabsContent>
        </Tabs>

        <ActionBar
          footer={dirty ? '有未保存的修改' : '规则已是最新'}
          actions={[
            { label: '重置', onClick: () => { form.resetFields(); setDirty(false); } },
            {
              label: '保存规则',
              primary: true,
              onClick: async () => {
                try {
                  await form.submit();
                  setDirty(false);
                  message.success('计费规则已保存');
                } catch (error) {
                  message.error(error.message);
                }
              },
            },
          ]}
        />
      </Form>
      <PageFooter />
    </div>
  );
}
