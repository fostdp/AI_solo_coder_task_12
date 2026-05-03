import unittest
import numpy as np
from balancer import ChemicalBalancer, ChemicalEquationError


class TestChemicalBalancer(unittest.TestCase):
    """化学方程式配平算法单元测试"""

    def setUp(self):
        """每个测试前初始化配平器"""
        self.balancer = ChemicalBalancer()

    # =========================================================================
    # 第一部分：化学式解析测试 (parse_formula)
    # =========================================================================

    def test_parse_formula_simple_element(self):
        """测试解析简单元素"""
        result = self.balancer.parse_formula('H2')
        self.assertEqual(result, {'H': 2})

    def test_parse_formula_two_elements(self):
        """测试解析包含两个元素的化学式"""
        result = self.balancer.parse_formula('H2O')
        self.assertEqual(result, {'H': 2, 'O': 1})

    def test_parse_formula_single_count(self):
        """测试解析系数为1的化学式"""
        result = self.balancer.parse_formula('NaCl')
        self.assertEqual(result, {'Na': 1, 'Cl': 1})

    def test_parse_formula_with_lowercase(self):
        """测试解析包含小写字母的元素符号"""
        result = self.balancer.parse_formula('Fe2O3')
        self.assertEqual(result, {'Fe': 2, 'O': 3})

    def test_parse_formula_complex(self):
        """测试解析复杂化学式"""
        result = self.balancer.parse_formula('C6H12O6')
        self.assertEqual(result, {'C': 6, 'H': 12, 'O': 6})

    def test_parse_formula_with_parentheses(self):
        """测试解析包含括号的化学式"""
        result = self.balancer.parse_formula('Ca(OH)2')
        self.assertEqual(result, {'Ca': 1, 'O': 2, 'H': 2})

    def test_parse_formula_with_parentheses_and_count(self):
        """测试解析包含括号和系数的化学式"""
        result = self.balancer.parse_formula('Al2(SO4)3')
        self.assertEqual(result, {'Al': 2, 'S': 3, 'O': 12})

    def test_parse_formula_nested_parentheses(self):
        """测试解析嵌套括号"""
        result = self.balancer.parse_formula('Ca3(PO4)2')
        self.assertEqual(result, {'Ca': 3, 'P': 2, 'O': 8})

    def test_parse_formula_mismatched_parentheses_raises_error(self):
        """测试括号不匹配抛出异常"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_formula('Ca(OH2')

    def test_parse_formula_mismatched_parentheses_raises_error2(self):
        """测试括号不匹配抛出异常（右括号过多）"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_formula('Ca)OH2')

    # =========================================================================
    # 第二部分：方程式解析测试 (parse_equation)
    # =========================================================================

    def test_parse_equation_simple(self):
        """测试解析简单方程式"""
        reactants, products, element_index = self.balancer.parse_equation('H2 + O2 -> H2O')
        self.assertEqual(reactants, ['H2', 'O2'])
        self.assertEqual(products, ['H2O'])
        self.assertIn('H', element_index)
        self.assertIn('O', element_index)

    def test_parse_equation_with_equals(self):
        """测试解析使用=分隔符的方程式"""
        reactants, products, element_index = self.balancer.parse_equation('H2 + O2 = H2O')
        self.assertEqual(reactants, ['H2', 'O2'])
        self.assertEqual(products, ['H2O'])

    def test_parse_equation_with_spaces(self):
        """测试解析包含多余空格的方程式"""
        reactants, products, element_index = self.balancer.parse_equation('  H2  +  O2  ->  H2O  ')
        self.assertEqual(reactants, ['H2', 'O2'])
        self.assertEqual(products, ['H2O'])

    def test_parse_equation_complex(self):
        """测试解析复杂方程式"""
        reactants, products, element_index = self.balancer.parse_equation(
            'KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2'
        )
        self.assertEqual(reactants, ['KMnO4', 'HCl'])
        self.assertEqual(products, ['KCl', 'MnCl2', 'H2O', 'Cl2'])

    def test_parse_equation_no_separator_raises_error(self):
        """测试无分隔符抛出异常"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_equation('H2 + O2 H2O')

    def test_parse_equation_empty_left_raises_error(self):
        """测试左边为空抛出异常"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_equation('-> H2O')

    def test_parse_equation_empty_right_raises_error(self):
        """测试右边为空抛出异常"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_equation('H2 + O2 ->')

    def test_parse_equation_multiple_separators_raises_error(self):
        """测试多个分隔符抛出异常"""
        with self.assertRaises(ChemicalEquationError):
            self.balancer.parse_equation('H2 -> O2 -> H2O')

    # =========================================================================
    # 第三部分：矩阵构建测试 (build_matrix)
    # =========================================================================

    def test_build_matrix_simple(self):
        """测试构建简单方程式的矩阵"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        element_index = {'H': 0, 'O': 1}
        
        matrix = self.balancer.build_matrix(reactants, products, element_index)
        
        expected = np.array([
            [2.0, 0.0, -2.0],
            [0.0, 2.0, -1.0]
        ])
        
        np.testing.assert_array_equal(matrix, expected)

    def test_build_matrix_water(self):
        """测试构建水的生成方程式矩阵"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        element_index = {'H': 0, 'O': 1}
        
        matrix = self.balancer.build_matrix(reactants, products, element_index)
        
        self.assertEqual(matrix.shape, (2, 3))
        self.assertEqual(matrix[0, 0], 2.0)
        self.assertEqual(matrix[1, 1], 2.0)
        self.assertEqual(matrix[0, 2], -2.0)
        self.assertEqual(matrix[1, 2], -1.0)

    # =========================================================================
    # 第四部分：完整配平测试 (balance)
    # =========================================================================

    def test_balance_water(self):
        """测试配平水的生成"""
        result = self.balancer.balance('H2 + O2 -> H2O')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '2H2 + O2 -> 2H2O')
        self.assertEqual(result['coefficients'], [2, 1, 2])

    def test_balance_iron_rust(self):
        """测试配平铁生锈"""
        result = self.balancer.balance('Fe + O2 -> Fe2O3')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '4Fe + 3O2 -> 2Fe2O3')
        self.assertEqual(result['coefficients'], [4, 3, 2])

    def test_balance_methane_combustion(self):
        """测试配平甲烷燃烧"""
        result = self.balancer.balance('CH4 + O2 -> CO2 + H2O')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'CH4 + 2O2 -> CO2 + 2H2O')
        self.assertEqual(result['coefficients'], [1, 2, 1, 2])

    def test_balance_acid_base_neutralization(self):
        """测试配平酸碱中和反应"""
        result = self.balancer.balance('H2SO4 + NaOH -> Na2SO4 + H2O')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'H2SO4 + 2NaOH -> Na2SO4 + 2H2O')
        self.assertEqual(result['coefficients'], [1, 2, 1, 2])

    def test_balance_kmno4_hcl(self):
        """测试配平高锰酸钾制氯气"""
        result = self.balancer.balance('KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '2KMnO4 + 16HCl -> 2KCl + 2MnCl2 + 8H2O + 5Cl2')
        self.assertEqual(result['coefficients'], [2, 16, 2, 2, 8, 5])

    def test_balance_with_parentheses(self):
        """测试配平包含括号的方程式"""
        result = self.balancer.balance('Ca(OH)2 + HCl -> CaCl2 + H2O')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'Ca(OH)2 + 2HCl -> CaCl2 + 2H2O')
        self.assertEqual(result['coefficients'], [1, 2, 1, 2])

    def test_balance_ammonia_synthesis(self):
        """测试配平合成氨"""
        result = self.balancer.balance('N2 + H2 -> NH3')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'N2 + 3H2 -> 2NH3')
        self.assertEqual(result['coefficients'], [1, 3, 2])

    def test_balance_phosphoric_acid(self):
        """测试配平磷酸相关反应"""
        result = self.balancer.balance('P4O10 + H2O -> H3PO4')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'P4O10 + 6H2O -> 4H3PO4')
        self.assertEqual(result['coefficients'], [1, 6, 4])

    def test_balance_butane_combustion(self):
        """测试配平丁烷燃烧"""
        result = self.balancer.balance('C4H10 + O2 -> CO2 + H2O')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '2C4H10 + 13O2 -> 8CO2 + 10H2O')
        self.assertEqual(result['coefficients'], [2, 13, 8, 10])

    # =========================================================================
    # 第五部分：错误处理测试
    # =========================================================================

    def test_balance_empty_equation(self):
        """测试空方程式"""
        result = self.balancer.balance('')
        
        self.assertFalse(result['success'])
        self.assertIn('方程式', result['error'])

    def test_balance_invalid_format(self):
        """测试无效格式方程式"""
        result = self.balancer.balance('H2 + O2')
        
        self.assertFalse(result['success'])
        self.assertIn('->', result['error'])

    def test_balance_gibberish(self):
        """测试乱码输入"""
        result = self.balancer.balance('abc123')
        
        self.assertFalse(result['success'])

    # =========================================================================
    # 第六部分：验证配平测试 (verify_balance)
    # =========================================================================

    def test_verify_balance_correct(self):
        """测试验证正确配平的方程式"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        coefficients = [2, 1, 2]
        
        self.assertTrue(self.balancer.verify_balance(reactants, products, coefficients))

    def test_verify_balance_incorrect(self):
        """测试验证错误配平的方程式"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        coefficients = [1, 1, 1]
        
        self.assertFalse(self.balancer.verify_balance(reactants, products, coefficients))

    # =========================================================================
    # 第七部分：元素颜色测试
    # =========================================================================

    def test_get_element_color_known(self):
        """测试获取已知元素的颜色"""
        self.assertEqual(self.balancer.get_element_color('H'), '#e74c3c')
        self.assertEqual(self.balancer.get_element_color('O'), '#3498db')
        self.assertEqual(self.balancer.get_element_color('C'), '#2c3e50')
        self.assertEqual(self.balancer.get_element_color('Fe'), '#7f8c8d')

    def test_get_element_color_unknown(self):
        """测试获取未知元素的颜色"""
        self.assertEqual(self.balancer.get_element_color('Xy'), '#636e72')

    # =========================================================================
    # 第八部分：HTML生成测试
    # =========================================================================

    def test_get_colored_html_generates_html(self):
        """测试生成彩色HTML"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        coefficients = [2, 1, 2]
        
        html = self.balancer.get_colored_html(reactants, products, coefficients)
        
        self.assertIn('coefficient', html)
        self.assertIn('element', html)
        self.assertIn('H', html)
        self.assertIn('O', html)
        self.assertIn('<sub>', html)
        self.assertIn('2', html)

    # =========================================================================
    # 第九部分：格式输出测试
    # =========================================================================

    def test_format_result(self):
        """测试格式化输出"""
        reactants = ['H2', 'O2']
        products = ['H2O']
        coefficients = [2, 1, 2]
        
        result = self.balancer.format_result(reactants, products, coefficients)
        
        self.assertEqual(result, '2H2 + O2 -> 2H2O')

    def test_format_result_with_one_coefficient(self):
        """测试格式化系数为1的输出"""
        reactants = ['CH4', 'O2']
        products = ['CO2', 'H2O']
        coefficients = [1, 2, 1, 2]
        
        result = self.balancer.format_result(reactants, products, coefficients)
        
        self.assertEqual(result, 'CH4 + 2O2 -> CO2 + 2H2O')


class TestBalancerEdgeCases(unittest.TestCase):
    """边界情况测试"""

    def setUp(self):
        self.balancer = ChemicalBalancer()

    def test_balance_simple_combination(self):
        """测试简单化合反应"""
        result = self.balancer.balance('Mg + O2 -> MgO')
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '2Mg + O2 -> 2MgO')

    def test_balance_decomposition(self):
        """测试分解反应"""
        result = self.balancer.balance('H2O2 -> H2O + O2')
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], '2H2O2 -> 2H2O + O2')

    def test_balance_single_replacement(self):
        """测试置换反应"""
        result = self.balancer.balance('Zn + HCl -> ZnCl2 + H2')
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'Zn + 2HCl -> ZnCl2 + H2')

    def test_balance_double_replacement(self):
        """测试复分解反应"""
        result = self.balancer.balance('AgNO3 + NaCl -> AgCl + NaNO3')
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'AgNO3 + NaCl -> AgCl + NaNO3')

    def test_balance_with_complex_formula(self):
        """测试包含复杂化学式的配平"""
        result = self.balancer.balance('C2H5OH + O2 -> CO2 + H2O')
        self.assertTrue(result['success'])
        self.assertEqual(result['balanced'], 'C2H5OH + 3O2 -> 2CO2 + 3H2O')


def create_test_report():
    """创建测试报告"""
    print("=" * 80)
    print("化学方程式配平算法单元测试报告")
    print("=" * 80)
    print()
    
    loader = unittest.TestLoader()
    
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestChemicalBalancer))
    suite.addTests(loader.loadTestsFromTestCase(TestBalancerEdgeCases))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 80)
    print("测试结果摘要")
    print("=" * 80)
    print(f"总测试数: {result.testsRun}")
    print(f"通过: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    if result.wasSuccessful():
        print("\n✓ 所有测试通过！")
    else:
        print("\n✗ 部分测试失败！")
    
    return result


if __name__ == '__main__':
    create_test_report()
