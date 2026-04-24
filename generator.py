# -*- coding: utf-8 -*-
"""
情景案例题生成器 - 核心生成模块
包含案例生成逻辑、评分管理、导出功能
"""

import json
import os
import random
from datetime import datetime
from config import (
    JOB_SCENARIOS, TRAINING_OBJECTIVES, CASE_TYPES,
    DEMO_CASES, COLORS, DIFFICULTY_LEVELS
)


class CaseQuestionGenerator:
    """情景案例题生成器核心类"""

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.cases_file = os.path.join(data_dir, "cases.json")
        self._ensure_data_dir()
        self._load_data()

    def _ensure_data_dir(self):
        """确保数据目录存在"""
        os.makedirs(self.data_dir, exist_ok=True)

    def _load_data(self):
        """加载数据"""
        if os.path.exists(self.cases_file):
            with open(self.cases_file, 'r', encoding='utf-8') as f:
                self.cases = json.load(f)
        else:
            self.cases = []

    def _save_cases(self):
        """保存案例"""
        with open(self.cases_file, 'w', encoding='utf-8') as f:
            json.dump(self.cases, f, ensure_ascii=False, indent=2)

    # ============== 案例生成 ==============

    def generate_case(self, scenario, objective, case_type, custom_content=None):
        """
        生成情景案例题

        Args:
            scenario: 岗位场景
            objective: 培训目标
            case_type: 案例类型
            custom_content: 自定义内容（可选）

        Returns:
            dict: 生成的案例
        """
        scenario_info = JOB_SCENARIOS.get(scenario, {})
        objective_info = TRAINING_OBJECTIVES.get(objective, {})
        type_info = CASE_TYPES.get(case_type, {})

        # 生成案例内容
        if custom_content:
            question = custom_content.get('question', '')
            options = custom_content.get('options', [])
        else:
            question, options = self._generate_question_and_options(
                scenario, scenario_info, objective, objective_info
            )

        # 生成答案和解析
        answer = self._generate_answer(options)
        analysis = self._generate_analysis(question, options, answer, objective)
        wrong_analysis = self._generate_wrong_analysis(options, answer, objective)

        case = {
            'id': self._generate_id(),
            'scenario': scenario,
            'scenario_icon': scenario_info.get('icon', '📋'),
            'objective': objective,
            'objective_icon': objective_info.get('icon', '🎯'),
            'case_type': case_type,
            'case_type_icon': type_info.get('icon', '📝'),
            'question': question,
            'options': options,
            'answer': answer,
            'score': 25,
            'analysis': analysis,
            'wrong_analysis': wrong_analysis,
            'knowledge_point': self._generate_knowledge_point(objective, scenario),
            'difficulty': self._generate_difficulty(case_type),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'used': False
        }

        self.cases.append(case)
        self._save_cases()

        return case

    def _generate_question_and_options(self, scenario, scenario_info, objective, objective_info):
        """生成问题题干和选项"""
        # 从示例场景中随机选择或生成
        example_scenarios = scenario_info.get('示例场景', [])
        base_scenario = random.choice(example_scenarios) if example_scenarios else f"{scenario}场景"

        # 生成问题模板
        templates = [
            f"你是某公司的{scenario}负责人，遇到以下情况：{base_scenario}。作为负责人，你认为最恰当的处理方式是？",
            f"在{scenario}工作中，你需要处理以下问题：{base_scenario}。请问你会如何应对？",
            f"假设你正在负责{scenario}相关的工作，遇到这样的挑战：{base_scenario}。你的最佳选择是？"
        ]

        question = random.choice(templates)

        # 生成选项
        options = self._generate_options(scenario, scenario_info, objective)

        return question, options

    def _generate_options(self, scenario, scenario_info, objective):
        """生成选项"""
        challenges = scenario_info.get('常见挑战', [])
        core_abilities = scenario_info.get('核心能力', [])

        # 生成四个选项
        option_templates = [
            # 正确选项（体现核心能力）
            f"积极应对，主动沟通协调，展现{core_abilities[0] if core_abilities else '专业能力'}，寻求共赢解决方案",
            # 较好选项
            f"冷静分析情况，权衡利弊后采取稳妥方案，体现了{objective}的能力要求",
            # 一般选项（有些问题但不致命）
            f"按常规流程处理，{random.choice(challenges) if challenges else '完成了基本工作'}，但可能不够完美",
            # 较差选项
            f"直接推卸责任或{['拖延不处理', '简单粗暴应对', '不加思考直接行动'][random.randint(0, 2)]}"
        ]

        # 打乱顺序
        random.shuffle(option_templates)

        options = [f"{chr(65 + i)}. {opt}" for i, opt in enumerate(option_templates)]

        return options

    def _generate_answer(self, options):
        """生成正确答案"""
        # 随机选择一个作为正确答案
        correct_idx = random.randint(0, 3)
        return chr(65 + correct_idx)

    def _generate_analysis(self, question, options, answer, objective):
        """生成正确答案解析"""
        answer_idx = ord(answer) - 65
        answer_text = options[answer_idx].split('. ', 1)[1] if '. ' in options[answer_idx] else options[answer_idx]

        analyses = [
            f"选择{answer}是最佳方案。{answer_text}。这种处理方式：1）符合{objective}的核心要求；2）能够有效解决问题；3）展现了专业的职业素养；4）有利于长期关系的维护。",
            f"答案是{answer}。这种做法{answer_text}。理由：1）体现了{objective}的精髓；2）在处理当前问题的同时考虑到了长远影响；3）展现了成熟的问题解决思路。",
            f"{answer}是正确的选择。{answer_text}。这符合职场{objective}的最佳实践，能够实现多方共赢的结果。"
        ]

        return random.choice(analyses)

    def _generate_wrong_analysis(self, options, answer, objective):
        """生成错误选项分析"""
        wrong_analysis = []
        answer_idx = ord(answer) - 65

        for i in range(4):
            if chr(65 + i) != answer:
                option_text = options[i].split('. ', 1)[1] if '. ' in options[i] else options[i]

                wrong_reasons = [
                    f"选项{chr(65 + i)}：{option_text}。这种做法虽然有一定道理，但容易引发新的问题，不够周全。",
                    f"选项{chr(65 + i)}：{option_text}。问题在于忽视了{objective}的核心理念，可能导致短视行为。",
                    f"选项{chr(65 + i)}：{option_text}。这属于典型的应对方式，缺乏对{objective}的深度理解。"
                ]
                wrong_analysis.append(random.choice(wrong_reasons))

        return wrong_analysis

    def _generate_knowledge_point(self, objective, scenario):
        """生成知识点"""
        knowledge_points = {
            "沟通能力": f"{scenario}场景下的沟通技巧：倾听为先，表达清晰，目标是达成共识",
            "问题解决": f"问题解决五步法：界定问题→分析原因→生成方案→评估选择→实施改进",
            "决策判断": f"决策判断原则：收集信息→权衡利弊→预判后果→承担责任→及时复盘",
            "团队协作": f"高效团队协作：明确分工→相互支持→定期沟通→共同复盘→持续改进",
            "情绪管理": f"情绪智能(EQ)：自我认知→自我调节→自我激励→同理心→社交技巧",
            "领导力": f"情境领导力：根据下属能力和意愿调整领导风格：指挥→教练→支持→授权",
            "客户服务": f"客户服务理念：客户满意度 = 感知价值 - 期望值；超越期望才能创造惊喜",
            "时间管理": f"时间管理四象限：重要紧急（立即做）、重要不紧急（计划做）、紧急不重要（委托做）、不紧急不重要（减少做）"
        }

        return knowledge_points.get(objective, f"{objective}在{scenario}中的应用要点")

    def _generate_difficulty(self, case_type):
        """生成难度等级"""
        if case_type == "情境判断":
            return "🌱 基础"
        elif case_type == "决策选择":
            return "🌿 进阶"
        elif case_type == "方案设计":
            return "🌳 综合"
        else:
            return "🌿 进阶"

    # ============== 批量生成 ==============

    def batch_generate(self, count=5, filters=None):
        """
        批量生成案例

        Args:
            count: 生成数量
            filters: 筛选条件 {scenario, objective, case_type}

        Returns:
            list: 生成的案例列表
        """
        generated = []

        for _ in range(count):
            # 随机选择
            if filters and filters.get('scenario'):
                scenario = filters['scenario']
            else:
                scenario = random.choice(list(JOB_SCENARIOS.keys()))

            if filters and filters.get('objective'):
                objective = filters['objective']
            else:
                objective = random.choice(list(TRAINING_OBJECTIVES.keys()))

            if filters and filters.get('case_type'):
                case_type = filters['case_type']
            else:
                case_type = random.choice(list(CASE_TYPES.keys()))

            case = self.generate_case(scenario, objective, case_type)
            generated.append(case)

        return generated

    # ============== 案例管理 ==============

    def get_all_cases(self):
        """获取所有案例"""
        return self.cases

    def get_case(self, case_id):
        """获取指定案例"""
        for case in self.cases:
            if case['id'] == case_id:
                return case
        return None

    def delete_case(self, case_id):
        """删除案例"""
        self.cases = [c for c in self.cases if c['id'] != case_id]
        self._save_cases()

    def search_cases(self, keyword):
        """搜索案例"""
        keyword = keyword.lower()
        results = []
        for case in self.cases:
            if (keyword in case['question'].lower() or
                keyword in case['scenario'].lower() or
                keyword in case['objective'].lower()):
                results.append(case)
        return results

    def filter_cases(self, filters):
        """筛选案例"""
        results = self.cases
        if filters.get('scenario'):
            results = [c for c in results if c['scenario'] == filters['scenario']]
        if filters.get('objective'):
            results = [c for c in results if c['objective'] == filters['objective']]
        if filters.get('case_type'):
            results = [c for c in results if c['case_type'] == filters['case_type']]
        if filters.get('difficulty'):
            results = [c for c in results if c['difficulty'] == filters['difficulty']]
        return results

    # ============== 导出功能 ==============

    def export_to_markdown(self, cases=None, include_answers=True):
        """导出为Markdown格式"""
        if cases is None:
            cases = self.cases

        md = f"# 情景案例题库\n\n"
        md += f"> 共有 {len(cases)} 道案例题 | 导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        md += "---\n\n"

        for i, case in enumerate(cases, 1):
            md += f"## 第{i}题\n\n"
            md += f"**【{case['scenario_icon']} 场景】** {case['scenario']} | "
            md += f"**【{case['objective_icon']} 目标】** {case['objective']} | "
            md += f"**【{case['difficulty']}】**\n\n"

            md += f"### 📋 题目\n\n{case['question']}\n\n"

            md += f"### 📝 选项\n\n"
            for opt in case['options']:
                md += f"{opt}\n\n"

            if include_answers:
                md += f"### ✅ 答案\n\n**{case['answer']}**（{case['score']}分）\n\n"
                md += f"### 📖 解析\n\n{case['analysis']}\n\n"

                if case.get('wrong_analysis'):
                    md += f"### ❌ 错误选项分析\n\n"
                    for wa in case['wrong_analysis']:
                        md += f"{wa}\n\n"

                md += f"### 💡 知识点\n\n{case['knowledge_point']}\n\n"

            md += "---\n\n"

        return md

    def export_to_text(self, cases=None, include_answers=True):
        """导出为纯文本格式（适合打印）"""
        if cases is None:
            cases = self.cases

        text = "=" * 50 + "\n"
        text += "       情景案例题测试卷\n"
        text += "=" * 50 + "\n\n"
        text += f"总分：{len(cases) * 25}分  |  时间：{len(cases) * 3}分钟\n\n"

        for i, case in enumerate(cases, 1):
            text += f"\n{'─' * 40}\n"
            text += f"第{i}题  [{case['scenario']} - {case['objective']}]\n"
            text += f"{'─' * 40}\n\n"

            text += f"{case['question']}\n\n"

            for opt in case['options']:
                text += f"  {opt}\n"

            text += f"\n答：______"

            if include_answers:
                text += f"\n答案：{case['answer']}"
                text += f"\n解析：{case['analysis'][:100]}..."

            text += "\n"

        return text

    def save_to_file(self, content, filename, file_type="markdown"):
        """保存到文件"""
        if file_type == "text":
            ext = ".txt"
        else:
            ext = ".md"

        filepath = os.path.join(self.data_dir, filename + ext)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath

    # ============== 演示数据 ==============

    def inject_demo_data(self):
        """注入演示数据"""
        for case in DEMO_CASES:
            case_copy = case.copy()
            case_copy['id'] = self._generate_id()
            case_copy['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.cases.append(case_copy)
        self._save_cases()
        return len(DEMO_CASES)

    # ============== 辅助方法 ==============

    def _generate_id(self):
        """生成唯一ID"""
        return f"case_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.cases) + 1}"

    def get_stats(self):
        """获取统计信息"""
        stats = {
            'total': len(self.cases),
            'by_scenario': {},
            'by_objective': {},
            'by_difficulty': {}
        }

        for case in self.cases:
            stats['by_scenario'][case['scenario']] = \
                stats['by_scenario'].get(case['scenario'], 0) + 1
            stats['by_objective'][case['objective']] = \
                stats['by_objective'].get(case['objective'], 0) + 1
            stats['by_difficulty'][case['difficulty']] = \
                stats['by_difficulty'].get(case['difficulty'], 0) + 1

        return stats
