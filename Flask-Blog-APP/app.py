from flask import Flask, render_template, request, redirect, url_for, flash, abort
from datetime import datetime
import json
import os
import uuid

app = Flask(__name__)
app.secret_key = 'quill-secret-key-2024'

DATA_FILE = 'posts.json'

def load_posts():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_posts(posts):
    with open(DATA_FILE, 'w') as f:
        json.dump(posts, f, indent=2)

def get_post(post_id):
    posts = load_posts()
    return next((p for p in posts if p['id'] == post_id), None)

@app.route('/')
def index():
    posts = load_posts()
    posts.sort(key=lambda x: x['created_at'], reverse=True)
    return render_template('index.html', posts=posts)

@app.route('/post/<post_id>')
def view_post(post_id):
    post = get_post(post_id)
    if not post:
        abort(404)
    return render_template('view.html', post=post)

@app.route('/create', methods=['GET', 'POST'])
def create_post():
    if request.method == 'POST':
        title   = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        author  = request.form.get('author', 'Anonymous').strip()
        tag     = request.form.get('tag', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('form.html', action='Create', post=request.form)

        posts = load_posts()
        new_post = {
            'id':         str(uuid.uuid4())[:8],
            'title':      title,
            'content':    content,
            'author':     author or 'Anonymous',
            'tag':        tag,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        posts.append(new_post)
        save_posts(posts)
        flash('Story published successfully! ✦', 'success')
        return redirect(url_for('view_post', post_id=new_post['id']))

    return render_template('form.html', action='Create', post={})

@app.route('/edit/<post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    posts = load_posts()
    idx = next((i for i, p in enumerate(posts) if p['id'] == post_id), None)
    if idx is None:
        abort(404)

    if request.method == 'POST':
        title   = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        author  = request.form.get('author', '').strip()
        tag     = request.form.get('tag', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('form.html', action='Edit', post=request.form)

        posts[idx].update({
            'title':      title,
            'content':    content,
            'author':     author or 'Anonymous',
            'tag':        tag,
            'updated_at': datetime.now().isoformat()
        })
        save_posts(posts)
        flash('Story updated! ✦', 'success')
        return redirect(url_for('view_post', post_id=post_id))

    return render_template('form.html', action='Edit', post=posts[idx])

@app.route('/delete/<post_id>', methods=['POST'])
def delete_post(post_id):
    posts = load_posts()
    posts = [p for p in posts if p['id'] != post_id]
    save_posts(posts)
    flash('Story deleted.', 'success')
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)