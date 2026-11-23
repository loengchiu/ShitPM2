import { useState } from 'react';
import {
  Button,
  Card,
  Checkbox,
  Col,
  DatePicker,
  Form,
  Input,
  InputNumber,
  Radio,
  Row,
  Select,
  Steps,
} from 'antd';
import { ArrowLeftOutlined, ArrowRightOutlined, SaveOutlined, SendOutlined } from '@ant-design/icons';
import { navigate } from '../../shared/useHashRoute.js';
import {
  ActionBar,
  DetailList,
  FormSection,
  PageFooter,
  PageHeader,
  useFeedback,
} from '../../shared/ui';

const STEP_FIELDS = [
  ['category', 'qty', 'dept', 'date'],
  ['type', 'person', 'reason'],
  ['confirmed'],
];

export default function FormDemo() {
  const [form] = Form.useForm();
  const { message } = useFeedback();
  const [step, setStep] = useState(0);
  const [summaryValues, setSummaryValues] = useState({});

  const goNext = async () => {
    try {
      await form.validateFields(STEP_FIELDS[step]);
      const allValues = form.getFieldsValue(true);
      setSummaryValues(allValues);
      setStep((prev) => prev + 1);
    } catch {
      message.error('请先补全当前步骤必填项');
    }
  };

  const goPrev = () => {
    setStep((prev) => Math.max(0, prev - 1));
  };

  const saveDraft = () => {
    const values = form.getFieldsValue(true);
    setSummaryValues(values);
    message.info('已保存当前出库申请草稿');
  };

  const submit = async () => {
    try {
      await form.validateFields(STEP_FIELDS[2]);
      message.success('出库申请已提交审批');
      navigate('/list-toolbar');
    } catch {
      message.error('请勾选确认项后再提交');
    }
  };

  const summaryItems = [
    { label: '资产类别', value: summaryValues.category },
    { label: '出库数量', value: summaryValues.qty },
    { label: '使用部门', value: summaryValues.dept },
    {
      label: '期望出库日期',
      value: summaryValues.date ? summaryValues.date.format('YYYY-MM-DD') : null,
    },
    { label: '出库类型', value: summaryValues.type },
    { label: '经办人', value: summaryValues.person },
    { label: '出库原因', value: summaryValues.reason, span: 2 },
    { label: '备注', value: summaryValues.remark, span: 2 },
  ];

  return (
    <>
      <PageHeader
        title="出库申请"
        subtitle="分步填写资产出库信息并提交审批"
        onBack={() => navigate('/list-toolbar')}
      />

      <Row gutter={16} align="top">
        <Col xs={24} md={6}>
          <Card title="申请步骤">
            <Steps
              orientation="vertical"
              current={step}
              items={[
                { title: '基本信息', content: '选择资产类别与领用部门' },
                { title: '领用说明', content: '填写经办人与出库用途' },
                { title: '汇总确认', content: '核对信息并提交审批' },
              ]}
            />
          </Card>
        </Col>
        <Col xs={24} md={18}>
          <Form form={form} layout="vertical" preserve initialValues={{ type: '正常出库' }}>
            <div style={{ display: step === 0 ? 'block' : 'none' }}>
              <FormSection title="第一步：资产基本信息">
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item
                      label="资产类别"
                      name="category"
                      rules={[{ required: true, message: '请选择资产类别' }]}
                    >
                      <Select
                        placeholder="请选择资产类别"
                        options={['固定资产', '低值易耗品', '办公用品'].map((v) => ({ value: v, label: v }))}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="出库数量"
                      name="qty"
                      rules={[{ required: true, message: '请输入出库数量' }]}
                    >
                      <InputNumber style={{ width: '100%' }} min={1} placeholder="请输入数量" />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="使用部门"
                      name="dept"
                      rules={[{ required: true, message: '请选择使用部门' }]}
                    >
                      <Select
                        placeholder="请选择使用部门"
                        options={['综合管理部', '物业管理部', '工程维修部', '安全保卫部'].map((v) => ({
                          value: v,
                          label: v,
                        }))}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="期望出库日期"
                      name="date"
                      rules={[{ required: true, message: '请选择期望出库日期' }]}
                    >
                      <DatePicker style={{ width: '100%' }} placeholder="请选择日期" />
                    </Form.Item>
                  </Col>
                </Row>
              </FormSection>
            </div>

            <div style={{ display: step === 1 ? 'block' : 'none' }}>
              <FormSection title="第二步：领用与用途说明">
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item label="出库类型" name="type">
                      <Radio.Group>
                        <Radio value="正常出库">正常出库</Radio>
                        <Radio value="借用">借用</Radio>
                        <Radio value="调拨">调拨</Radio>
                      </Radio.Group>
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="经办人"
                      name="person"
                      rules={[{ required: true, message: '请输入经办人' }]}
                    >
                      <Input placeholder="请输入经办人姓名" />
                    </Form.Item>
                  </Col>
                  <Col span={24}>
                    <Form.Item
                      label="出库原因"
                      name="reason"
                      rules={[{ required: true, message: '请填写出库原因' }]}
                    >
                      <Input.TextArea rows={3} placeholder="请填写出库原因、用途及使用地点" />
                    </Form.Item>
                  </Col>
                  <Col span={24}>
                    <Form.Item label="备注" name="remark">
                      <Input.TextArea rows={2} placeholder="其他补充说明" />
                    </Form.Item>
                  </Col>
                </Row>
              </FormSection>
            </div>

            <div style={{ display: step === 2 ? 'block' : 'none' }}>
              <DetailList title="申请信息汇总" items={summaryItems} variant="pair" />
              <FormSection title="提交确认">
                <Form.Item
                  name="confirmed"
                  label="确认承诺"
                  valuePropName="checked"
                  rules={[
                    {
                      validator: (_, val) =>
                        val ? Promise.resolve() : Promise.reject(new Error('请确认出库明细无误')),
                    },
                  ]}
                >
                  <Checkbox>我已核对以上资产名称、数量及使用部门信息准确无误</Checkbox>
                </Form.Item>
              </FormSection>
            </div>
          </Form>
        </Col>
      </Row>

      <PageFooter />

      <ActionBar>
        <Button icon={<SaveOutlined />} onClick={saveDraft}>
          存为草稿
        </Button>
        {step > 0 ? (
          <Button icon={<ArrowLeftOutlined />} onClick={goPrev}>
            上一步
          </Button>
        ) : null}
        {step < 2 ? (
          <Button type="primary" icon={<ArrowRightOutlined />} onClick={goNext}>
            下一步
          </Button>
        ) : (
          <Button type="primary" icon={<SendOutlined />} onClick={submit}>
            提交申请
          </Button>
        )}
      </ActionBar>
    </>
  );
}
