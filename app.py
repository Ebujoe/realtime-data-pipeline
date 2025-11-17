from flask import Flask, render_template, jsonify
import random
import time
from datetime import datetime
import json

app = Flask(__name__)

# simulating real stock data - in production this would pull from actual APIs
class DataPipeline:
    def __init__(self):
        self.stocks = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
        self.base_prices = {
            'AAPL': 180.0,
            'GOOGL': 140.0,
            'MSFT': 380.0,
            'AMZN': 145.0,
            'TSLA': 245.0
        }
        self.data_buffer = []
        
    def generate_market_data(self):
        """
        Simulates real-time market data generation
        In production, this would connect to actual market APIs
        """
        stock = random.choice(self.stocks)
        base = self.base_prices[stock]
        
        # simulate realistic price movements
        change_percent = random.uniform(-2.0, 2.0)
        new_price = base * (1 + change_percent / 100)
        
        data_point = {
            'symbol': stock,
            'price': round(new_price, 2),
            'volume': random.randint(1000, 50000),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'change': round(change_percent, 2)
        }
        
        return data_point
    
    def process_data(self, raw_data):
        """
        Data transformation layer - cleans and validates data
        """
        # validate data quality
        if raw_data['price'] <= 0:
            return None
            
        # calculate additional metrics
        raw_data['value'] = round(raw_data['price'] * raw_data['volume'], 2)
        raw_data['status'] = 'up' if raw_data['change'] >= 0 else 'down'
        
        return raw_data
    
    def get_pipeline_stats(self):
        """
        Aggregates pipeline metrics for monitoring
        """
        if not self.data_buffer:
            return {}
            
        total_volume = sum(d['volume'] for d in self.data_buffer)
        avg_price = sum(d['price'] for d in self.data_buffer) / len(self.data_buffer)
        
        return {
            'total_records': len(self.data_buffer),
            'total_volume': total_volume,
            'avg_price': round(avg_price, 2),
            'last_update': datetime.now().strftime('%H:%M:%S')
        }

pipeline = DataPipeline()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stream')
def stream_data():
    """
    Endpoint that simulates real-time data streaming
    """
    # generate raw data
    raw = pipeline.generate_market_data()
    
    # process through pipeline
    processed = pipeline.process_data(raw)
    
    if processed:
        # add to buffer for analytics
        pipeline.data_buffer.append(processed)
        
        # keep buffer size manageable
        if len(pipeline.data_buffer) > 100:
            pipeline.data_buffer.pop(0)
    
    return jsonify(processed)

@app.route('/api/stats')
def get_stats():
    """
    Returns aggregated pipeline statistics
    """
    return jsonify(pipeline.get_pipeline_stats())

@app.route('/api/history')
def get_history():
    """
    Returns recent pipeline data for visualization
    """
    return jsonify(pipeline.data_buffer[-20:])

if __name__ == '__main__':
    app.run(debug=True, port=5000)