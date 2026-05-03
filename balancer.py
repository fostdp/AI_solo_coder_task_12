import re
import numpy as np
from typing import Dict, List, Tuple, Optional


class ChemicalEquationError(Exception):
    pass


class ChemicalBalancer:
    def __init__(self):
        self.element_colors = {
            'H': '#e74c3c', 'O': '#3498db', 'C': '#2c3e50', 'N': '#9b59b6',
            'S': '#f39c12', 'Cl': '#27ae60', 'Na': '#e67e22', 'Fe': '#7f8c8d',
            'Cu': '#1abc9c', 'Zn': '#f1c40f', 'Ca': '#d35400', 'K': '#8e44ad',
            'Al': '#95a5a6', 'Mg': '#34495e', 'P': '#e91e63', 'Mn': '#607d8b',
            'Ag': '#bdc3c7', 'Ba': '#2980b9', 'Pb': '#16a085', 'Au': '#f39c12',
        }
        self.default_color = '#636e72'

    def get_element_color(self, element: str) -> str:
        return self.element_colors.get(element, self.default_color)

    def parse_formula(self, formula: str) -> Dict[str, int]:
        elements = {}
        pattern = r'([A-Z][a-z]?)(\d*)'
        i = 0
        while i < len(formula):
            if formula[i] == '(':
                j = i + 1
                depth = 1
                while j < len(formula) and depth > 0:
                    if formula[j] == '(':
                        depth += 1
                    elif formula[j] == ')':
                        depth -= 1
                    j += 1
                if depth != 0:
                    raise ChemicalEquationError(f"括号不匹配: {formula}")
                inner = formula[i+1:j-1]
                k = j
                while k < len(formula) and formula[k].isdigit():
                    k += 1
                multiplier = int(formula[j:k]) if j < k else 1
                inner_elements = self.parse_formula(inner)
                for elem, count in inner_elements.items():
                    elements[elem] = elements.get(elem, 0) + count * multiplier
                i = k
            else:
                match = re.match(pattern, formula[i:])
                if match:
                    elem = match.group(1)
                    count_str = match.group(2)
                    count = int(count_str) if count_str else 1
                    elements[elem] = elements.get(elem, 0) + count
                    i += len(match.group(0))
                else:
                    raise ChemicalEquationError(f"无法解析化学式: {formula}")
        return elements

    def parse_equation(self, equation: str) -> Tuple[List[str], List[str], Dict[str, int]]:
        equation = equation.strip()
        equation = equation.replace(' ', '')
        if '->' not in equation:
            if '=' in equation:
                equation = equation.replace('=', '->')
            else:
                raise ChemicalEquationError("方程式必须包含 '->' 或 '=' 分隔符")
        
        parts = equation.split('->')
        if len(parts) != 2:
            raise ChemicalEquationError("方程式格式错误，只能有一个 '->'")
        
        left_side = parts[0].strip()
        right_side = parts[1].strip()
        
        if not left_side or not right_side:
            raise ChemicalEquationError("方程式两边不能为空")
        
        reactants = self.split_compounds(left_side)
        products = self.split_compounds(right_side)
        
        all_elements = set()
        for compound in reactants + products:
            elements = self.parse_formula(compound)
            all_elements.update(elements.keys())
        
        elements_order = sorted(all_elements)
        element_index = {elem: idx for idx, elem in enumerate(elements_order)}
        
        return reactants, products, element_index

    def split_compounds(self, side: str) -> List[str]:
        compounds = []
        parts = side.split('+')
        for part in parts:
            part = part.strip()
            if part:
                compounds.append(part)
            else:
                raise ChemicalEquationError("化学式不能为空")
        return compounds

    def build_matrix(self, reactants: List[str], products: List[str], 
                      element_index: Dict[str, int]) -> np.ndarray:
        num_elements = len(element_index)
        num_compounds = len(reactants) + len(products)
        
        matrix = np.zeros((num_elements, num_compounds), dtype=float)
        
        for col, compound in enumerate(reactants):
            elements = self.parse_formula(compound)
            for elem, count in elements.items():
                row = element_index[elem]
                matrix[row, col] = count
        
        for col, compound in enumerate(products):
            elements = self.parse_formula(compound)
            col_idx = len(reactants) + col
            for elem, count in elements.items():
                row = element_index[elem]
                matrix[row, col_idx] = -count
        
        return matrix

    def gaussian_elimination(self, matrix: np.ndarray) -> Optional[np.ndarray]:
        m, n = matrix.shape
        
        augmented = matrix.copy()
        
        rank = 0
        for col in range(n):
            pivot_row = None
            for row in range(rank, m):
                if abs(augmented[row, col]) > 1e-10:
                    pivot_row = row
                    break
            
            if pivot_row is None:
                continue
            
            if pivot_row != rank:
                augmented[[rank, pivot_row]] = augmented[[pivot_row, rank]]
            
            augmented[rank] = augmented[rank] / augmented[rank, col]
            
            for row in range(m):
                if row != rank and abs(augmented[row, col]) > 1e-10:
                    factor = augmented[row, col]
                    augmented[row] = augmented[row] - factor * augmented[rank]
            
            rank += 1
        
        if rank < n - 1:
            return None
        
        solution = np.zeros(n)
        solution[-1] = 1.0
        
        for row in range(rank - 1, -1, -1):
            pivot_col = -1
            for col in range(n):
                if abs(augmented[row, col]) > 1e-10:
                    pivot_col = col
                    break
            
            if pivot_col == -1 or pivot_col >= n - 1:
                continue
            
            sum_val = 0.0
            for col in range(pivot_col + 1, n):
                sum_val += augmented[row, col] * solution[col]
            solution[pivot_col] = -sum_val / augmented[row, pivot_col]
        
        return solution

    def normalize_coefficients(self, solution: np.ndarray) -> List[int]:
        solution = np.array(solution)
        if np.all(np.abs(solution) < 1e-10):
            raise ChemicalEquationError("无法找到有效解")
        
        non_zero = np.abs(solution) > 1e-10
        if not np.any(non_zero):
            raise ChemicalEquationError("无法找到有效解")
        
        min_val = np.min(np.abs(solution[non_zero]))
        if min_val > 1e-10:
            solution = solution / min_val
        
        for i, val in enumerate(solution):
            if abs(val) < 1e-10:
                solution[i] = 0
            elif abs(val - round(val)) < 0.001:
                solution[i] = round(val)
        
        for multiplier in range(1, 100):
            all_int = True
            for val in solution:
                if abs(val) > 1e-10:
                    product = val * multiplier
                    if abs(product - round(product)) > 0.001:
                        all_int = False
                        break
            if all_int:
                solution = solution * multiplier
                break
        
        coefficients = []
        for val in solution:
            if abs(val) < 1e-10:
                coefficients.append(0)
            else:
                coefficients.append(int(round(val)))
        
        if any(c < 0 for c in coefficients):
            coefficients = [-c if c < 0 else c for c in coefficients]
        
        if any(c == 0 for c in coefficients):
            raise ChemicalEquationError("无法找到有效的配平系数，可能方程式无法配平")
        
        return coefficients

    def verify_balance(self, reactants: List[str], products: List[str],
                        coefficients: List[int]) -> bool:
        reactant_coeffs = coefficients[:len(reactants)]
        product_coeffs = coefficients[len(reactants):]
        
        left_elements = {}
        for i, compound in enumerate(reactants):
            elements = self.parse_formula(compound)
            for elem, count in elements.items():
                left_elements[elem] = left_elements.get(elem, 0) + count * reactant_coeffs[i]
        
        right_elements = {}
        for i, compound in enumerate(products):
            elements = self.parse_formula(compound)
            for elem, count in elements.items():
                right_elements[elem] = right_elements.get(elem, 0) + count * product_coeffs[i]
        
        if set(left_elements.keys()) != set(right_elements.keys()):
            return False
        
        for elem in left_elements:
            if left_elements[elem] != right_elements[elem]:
                return False
        
        return True

    def format_result(self, reactants: List[str], products: List[str],
                       coefficients: List[int]) -> str:
        reactant_parts = []
        for i, compound in enumerate(reactants):
            coeff = coefficients[i]
            if coeff == 1:
                reactant_parts.append(compound)
            else:
                reactant_parts.append(f"{coeff}{compound}")
        
        product_parts = []
        for i, compound in enumerate(products):
            coeff = coefficients[len(reactants) + i]
            if coeff == 1:
                product_parts.append(compound)
            else:
                product_parts.append(f"{coeff}{compound}")
        
        return " + ".join(reactant_parts) + " -> " + " + ".join(product_parts)

    def get_colored_html(self, reactants: List[str], products: List[str],
                          coefficients: List[int]) -> str:
        def colorize_compound(compound: str, coefficient: int) -> str:
            result = ""
            if coefficient != 1:
                result += f'<span class="coefficient">{coefficient}</span>'
            
            i = 0
            while i < len(compound):
                if compound[i] == '(':
                    result += '('
                    i += 1
                elif compound[i] == ')':
                    result += ')'
                    i += 1
                elif compound[i].isdigit():
                    num_str = ""
                    while i < len(compound) and compound[i].isdigit():
                        num_str += compound[i]
                        i += 1
                    result += f'<sub>{num_str}</sub>'
                elif compound[i].isupper():
                    elem = compound[i]
                    i += 1
                    if i < len(compound) and compound[i].islower():
                        elem += compound[i]
                        i += 1
                    color = self.get_element_color(elem)
                    result += f'<span class="element" style="color: {color}">{elem}</span>'
                else:
                    result += compound[i]
                    i += 1
            
            return result

        reactant_parts = []
        for i, compound in enumerate(reactants):
            coeff = coefficients[i]
            reactant_parts.append(f'<span class="compound">{colorize_compound(compound, coeff)}</span>')
        
        product_parts = []
        for i, compound in enumerate(products):
            coeff = coefficients[len(reactants) + i]
            product_parts.append(f'<span class="compound">{colorize_compound(compound, coeff)}</span>')
        
        return (
            '<div class="equation-result">'
            + ' <span class="plus">+</span> '.join(reactant_parts)
            + ' <span class="arrow">→</span> '
            + ' <span class="plus">+</span> '.join(product_parts)
            + '</div>'
        )

    def balance(self, equation: str) -> dict:
        try:
            reactants, products, element_index = self.parse_equation(equation)
            
            if len(reactants) == 0 or len(products) == 0:
                raise ChemicalEquationError("方程式两边必须至少有一个化合物")
            
            matrix = self.build_matrix(reactants, products, element_index)
            
            solution = self.gaussian_elimination(matrix)
            
            if solution is None:
                raise ChemicalEquationError("无法解此方程式，可能方程式有误或无法配平")
            
            coefficients = self.normalize_coefficients(solution)
            
            if not self.verify_balance(reactants, products, coefficients):
                raise ChemicalEquationError("配平验证失败，方程式可能无法配平")
            
            balanced_equation = self.format_result(reactants, products, coefficients)
            colored_html = self.get_colored_html(reactants, products, coefficients)
            
            return {
                'success': True,
                'original': equation,
                'balanced': balanced_equation,
                'colored_html': colored_html,
                'reactants': reactants,
                'products': products,
                'coefficients': coefficients
            }
            
        except ChemicalEquationError as e:
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"配平过程中发生错误: {str(e)}"
            }
