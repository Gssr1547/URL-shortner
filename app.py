from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import random
import string
import validators
from database import init_db, add_url, get_original_url, increment_clicks, get_url_stats

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key

# Initialize database
init_db()

def generate_short_code(length=6):
    """Generate a random short code"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shorten', methods=['POST'])
def shorten_url():
    original_url = request.form.get('url')
    custom_code = request.form.get('custom_code', '').strip()
    
    # Validate URL
    if not original_url:
        flash('Please enter a URL', 'error')
        return redirect(url_for('index'))
    
    if not validators.url(original_url):
        flash('Please enter a valid URL', 'error')
        return redirect(url_for('index'))
    
    # Generate or use custom short code
    if custom_code:
        short_code = custom_code
    else:
        short_code = generate_short_code()
    
    # Add to database
    success = add_url(original_url, short_code)
    
    if not success:
        if custom_code:
            flash('Custom code already exists. Please choose a different one.', 'error')
        else:
            # Regenerate if there's a collision (very rare but possible)
            short_code = generate_short_code(7)
            success = add_url(original_url, short_code)
            
            if not success:
                flash('Error creating short URL. Please try again.', 'error')
                return redirect(url_for('index'))
    
    short_url = f"{request.host_url}{short_code}"
    flash(f'Short URL created: <a href="{short_url}" target="_blank">{short_url}</a>', 'success')
    return redirect(url_for('index'))

@app.route('/<short_code>')
def redirect_to_url(short_code):
    original_url = get_original_url(short_code)
    if original_url:
        increment_clicks(short_code)
        return redirect(original_url)
    else:
        return render_template('redirect.html', error="URL not found"), 404

@app.route('/api/shorten', methods=['POST'])
def api_shorten_url():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'URL is required'}), 400
    
    original_url = data['url']
    custom_code = data.get('custom_code', '').strip()
    
    if not validators.url(original_url):
        return jsonify({'error': 'Invalid URL'}), 400
    
    if custom_code:
        short_code = custom_code
    else:
        short_code = generate_short_code()
    
    success = add_url(original_url, short_code)
    
    if not success:
        if custom_code:
            return jsonify({'error': 'Custom code already exists'}), 409
        else:
            short_code = generate_short_code(7)
            success = add_url(original_url, short_code)
            
            if not success:
                return jsonify({'error': 'Failed to create short URL'}), 500
    
    short_url = f"{request.host_url}{short_code}"
    return jsonify({'short_url': short_url, 'original_url': original_url})

if __name__ == '__main__':
    app.run(debug=True, port=5500)