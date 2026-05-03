from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from balancer import ChemicalBalancer
from database import (
    init_db, save_experiment, get_all_experiments, 
    get_experiments_by_date, get_available_dates,
    clear_all_experiments, get_experiment_count
)

app = Flask(__name__)
CORS(app)

balancer = ChemicalBalancer()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/balance', methods=['POST'])
def balance_equation():
    try:
        data = request.get_json()
        if not data or 'equation' not in data:
            return jsonify({
                'success': False,
                'error': '请输入化学方程式'
            }), 400
        
        equation = data['equation'].strip()
        if not equation:
            return jsonify({
                'success': False,
                'error': '方程式不能为空'
            }), 400
        
        result = balancer.balance(equation)
        
        if result['success']:
            try:
                save_experiment(
                    original_equation=result['original'],
                    balanced_equation=result['balanced'],
                    colored_html=result['colored_html']
                )
            except Exception as e:
                app.logger.error(f"保存实验记录失败: {e}")
            
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        app.logger.error(f"配平方程式时出错: {e}")
        return jsonify({
            'success': False,
            'error': f'服务器内部错误: {str(e)}'
        }), 500


@app.route('/api/experiments', methods=['GET'])
def get_experiments():
    try:
        date_filter = request.args.get('date', None)
        
        if date_filter:
            experiments = get_experiments_by_date(date_filter)
        else:
            experiments = get_all_experiments()
        
        available_dates = get_available_dates()
        total_count = get_experiment_count()
        
        return jsonify({
            'success': True,
            'experiments': experiments,
            'available_dates': available_dates,
            'total_count': total_count,
            'filtered_count': len(experiments)
        }), 200
        
    except Exception as e:
        app.logger.error(f"获取实验记录时出错: {e}")
        return jsonify({
            'success': False,
            'error': f'获取记录失败: {str(e)}'
        }), 500


@app.route('/api/experiments/clear', methods=['DELETE'])
def clear_experiments():
    try:
        count = get_experiment_count()
        if count == 0:
            return jsonify({
                'success': True,
                'message': '没有记录需要清空',
                'deleted_count': 0
            }), 200
        
        clear_all_experiments()
        
        return jsonify({
            'success': True,
            'message': f'已成功清空 {count} 条记录',
            'deleted_count': count
        }), 200
        
    except Exception as e:
        app.logger.error(f"清空实验记录时出错: {e}")
        return jsonify({
            'success': False,
            'error': f'清空记录失败: {str(e)}'
        }), 500


@app.route('/api/status', methods=['GET'])
def status():
    try:
        count = get_experiment_count()
        return jsonify({
            'success': True,
            'status': 'running',
            'experiment_count': count
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'error',
            'error': str(e)
        }), 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='127.0.0.1', port=5001)
