from flask import Blueprint, render_template, redirect, url_for, flash, session, jsonify, request
from flask_login import login_required, current_user, login_user
from app import db
from app.models import Photo, Service, Contact, Comment, User

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def index():
    photos = Photo.query.order_by(Photo.upload_date.desc()).all()
    services = Service.query.limit(3).all()
    return render_template('public/index.html', photos=photos, services=services)

@public_bp.route('/services')
def services():
    services = Service.query.order_by(Service.title.asc()).all()
    return render_template('public/services.html', services=services)

@public_bp.route('/contact')
def contact():
    return render_template('public/contact.html')

@public_bp.route('/cv-profile')
def cv_profile():
    return render_template('public/cv_profile.html')

@public_bp.route('/like/<int:photo_id>', methods=['POST'])
def like(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    
    if 'liked_photos' not in session:
        session['liked_photos'] = []
    
    liked_photos_list = session['liked_photos']

    if photo_id in liked_photos_list:
        liked_photos_list.remove(photo_id)
        photo.likes -= 1
        is_liked = False
    else:
        liked_photos_list.append(photo_id)
        photo.likes += 1
        is_liked = True
    
    session['liked_photos'] = liked_photos_list
    db.session.commit()
    
    return jsonify({
        'likes': photo.likes,
        'is_liked': is_liked,
    })

# --- Rute Pendaftaran Pengguna ---
@public_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('public.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        user_by_email = User.query.filter_by(email=email).first()
        if user_by_email:
            flash('Email sudah terdaftar. Gunakan email lain.', 'error')
            return redirect(url_for('public.register'))
        
        user_by_username = User.query.filter_by(username=username).first()
        if user_by_username:
            flash('Username sudah digunakan. Gunakan username lain.', 'error')
            return redirect(url_for('public.register'))

        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Akun berhasil dibuat! Silakan login untuk berkomentar.', 'success')
        return redirect(url_for('public.login'))
        
    return render_template('public/register.html')

# --- Rute Login Publik BARU ---
@public_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('public.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash('Login berhasil!', 'success')
            if user.is_admin:
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('public.index'))
        else:
            flash('Login gagal. Periksa email atau kata sandi Anda.', 'error')
            return redirect(url_for('public.login'))
            
    return render_template('public/login.html')

# --- Rute untuk Detail dan Komentar Foto ---
@public_bp.route('/photo/<int:photo_id>', methods=['GET', 'POST'])
def photo_detail(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    comments = Comment.query.filter_by(photo_id=photo_id).order_by(Comment.timestamp.desc()).all()

    if request.method == 'POST' and current_user.is_authenticated:
        comment_text = request.form.get('comment_text')
        if comment_text:
            new_comment = Comment(
                text=comment_text,
                user_id=current_user.id,
                photo_id=photo.id
            )
            db.session.add(new_comment)
            db.session.commit()
            flash('Komentar berhasil dikirim!', 'success')
            return redirect(url_for('public.photo_detail', photo_id=photo.id))
    
    return render_template('public/photo_detail.html', photo=photo, comments=comments)

# --- Rute Profil Pengguna BARU ---
@public_bp.route('/profile/<string:username>')
def user_profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    user_comments = Comment.query.filter_by(user_id=user.id).order_by(Comment.timestamp.desc()).limit(10).all()
    return render_template('public/profile.html', user=user, user_comments=user_comments)