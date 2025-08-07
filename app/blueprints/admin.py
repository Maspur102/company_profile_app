from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import User, Photo, Service, Contact, Comment

admin_bp = Blueprint('admin', __name__)

# Mengatur folder tempat foto diunggah
UPLOAD_FOLDER = 'app/static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Fungsi helper untuk memeriksa ekstensi file
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@admin_bp.route('/')
@login_required
def dashboard():
    if not current_user.is_admin:
        flash('Anda tidak memiliki akses ke halaman ini.', 'error')
        return redirect(url_for('public.index'))
    
    # Mengambil jumlah data dari database
    photo_count = Photo.query.count()
    user_count = User.query.count()
    comment_count = Comment.query.count()
    
    return render_template('admin/dashboard.html', 
                           photo_count=photo_count, 
                           user_count=user_count, 
                           comment_count=comment_count)

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember_me = request.form.get('remember_me')
        user = User.query.filter_by(email=email).first()

        # Periksa apakah pengguna adalah admin
        if user and user.check_password(password) and user.is_admin:
            login_user(user, remember=remember_me)
            flash('Login berhasil!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Login gagal. Periksa email atau kata sandi Anda.', 'error')
            return redirect(url_for('admin.login'))

    return render_template('admin/login.html')

@admin_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('public.index'))


# --- Rute-rute Manajemen Foto ---
@admin_bp.route('/photos')
@login_required
def photos_list():
    photos = Photo.query.order_by(Photo.upload_date.desc()).all()
    return render_template('admin/photos/list.html', photos=photos)

@admin_bp.route('/photos/add', methods=['GET', 'POST'])
@login_required
def photos_add():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Tidak ada file yang diunggah.', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('Tidak ada file yang dipilih.', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            new_photo = Photo(
                title=request.form.get('title'),
                description=request.form.get('description'),
                filename=filename,
                is_premium='is_premium' in request.form
            )
            db.session.add(new_photo)
            db.session.commit()
            flash('Foto berhasil diunggah.', 'success')
            return redirect(url_for('admin.photos_list'))
        else:
            flash('Jenis file tidak diizinkan. Gunakan PNG, JPG, JPEG, atau GIF.', 'error')
            
    return render_template('admin/photos/add.html')

@admin_bp.route('/photos/edit/<int:photo_id>', methods=['GET', 'POST'])
@login_required
def photos_edit(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    if request.method == 'POST':
        photo.title = request.form.get('title')
        photo.description = request.form.get('description')
        photo.is_premium = 'is_premium' in request.form
        
        db.session.commit()
        flash('Foto berhasil diperbarui.', 'success')
        return redirect(url_for('admin.photos_list'))
        
    return render_template('admin/photos/edit.html', photo=photo)

@admin_bp.route('/photos/delete/<int:photo_id>', methods=['POST'])
@login_required
def photos_delete(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    # Hapus file foto dari server
    try:
        os.remove(os.path.join(UPLOAD_FOLDER, photo.filename))
    except FileNotFoundError:
        pass #abaikan jika file tidak ditemukan
        
    db.session.delete(photo)
    db.session.commit()
    flash('Foto berhasil dihapus.', 'success')
    return redirect(url_for('admin.photos_list'))


# --- Rute-rute Manajemen Pengguna ---
@admin_bp.route('/users')
@login_required
def users_list():
    users = User.query.order_by(User.username.asc()).all()
    return render_template('admin/users/list.html', users=users)

@admin_bp.route('/users/add', methods=['GET', 'POST'])
@login_required
def users_add():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        is_admin = 'is_admin' in request.form

        user_by_email = User.query.filter_by(email=email).first()
        if user_by_email:
            flash('Email sudah terdaftar. Gunakan email lain.', 'error')
            return redirect(url_for('admin.users_add'))
        
        user_by_username = User.query.filter_by(username=username).first()
        if user_by_username:
            flash('Username sudah digunakan. Gunakan username lain.', 'error')
            return redirect(url_for('admin.users_add'))

        new_user = User(username=username, email=email, is_admin=is_admin)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Pengguna baru berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.users_list'))

    return render_template('admin/users/add.html')

@admin_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def users_edit(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.username = request.form.get('username')
        user.email = request.form.get('email')
        user.is_admin = 'is_admin' in request.form
        db.session.commit()
        flash('Pengguna berhasil diperbarui.', 'success')
        return redirect(url_for('admin.users_list'))
    
    return render_template('admin/users/edit.html', user=user)

@admin_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
def users_delete(user_id):
    user = User.query.get_or_404(user_id)
    # Mencegah admin menghapus dirinya sendiri
    if current_user.id == user.id:
        flash('Anda tidak dapat menghapus akun Anda sendiri.', 'error')
        return redirect(url_for('admin.users_list'))
    
    # Hapus semua komentar yang dibuat oleh pengguna ini
    Comment.query.filter_by(user_id=user.id).delete()
    
    db.session.delete(user)
    db.session.commit()
    flash('Pengguna berhasil dihapus.', 'success')
    return redirect(url_for('admin.users_list'))

# --- Rute-rute Manajemen Layanan ---
@admin_bp.route('/services')
@login_required
def services_list():
    services = Service.query.order_by(Service.title).all()
    return render_template('admin/services/list.html', services=services)

@admin_bp.route('/services/add', methods=['GET', 'POST'])
@login_required
def services_add():
    if request.method == 'POST':
        new_service = Service(
            title=request.form.get('title'),
            description=request.form.get('description'),
            price=request.form.get('price')
        )
        db.session.add(new_service)
        db.session.commit()
        flash('Layanan berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.services_list'))
    
    return render_template('admin/services/add.html')

@admin_bp.route('/services/edit/<int:service_id>', methods=['GET', 'POST'])
@login_required
def services_edit(service_id):
    service = Service.query.get_or_404(service_id)
    if request.method == 'POST':
        service.title = request.form.get('title')
        service.description = request.form.get('description')
        service.price = request.form.get('price')
        db.session.commit()
        flash('Layanan berhasil diperbarui.', 'success')
        return redirect(url_for('admin.services_list'))
    
    return render_template('admin/services/edit.html', service=service)

@admin_bp.route('/services/delete/<int:service_id>', methods=['POST'])
@login_required
def services_delete(service_id):
    service = Service.query.get_or_404(service_id)
    db.session.delete(service)
    db.session.commit()
    flash('Layanan berhasil dihapus.', 'success')
    return redirect(url_for('admin.services_list'))


# --- Rute-rute Manajemen Kontak ---
@admin_bp.route('/contact', methods=['GET', 'POST'])
@login_required
def contact_edit():
    contact = Contact.query.first()
    if not contact:
        contact = Contact(website_name='Photography Company', copyright_text='© 2025 Photography Company. All Rights Reserved.', address='', phone='', email='')
        db.session.add(contact)
        db.session.commit()
    
    if request.method == 'POST':
        contact.website_name = request.form.get('website_name')
        contact.copyright_text = request.form.get('copyright_text')
        contact.address = request.form.get('address')
        contact.phone = request.form.get('phone')
        contact.email = request.form.get('email')
        db.session.commit()
        flash('Informasi kontak berhasil diperbarui.', 'success')
        return redirect(url_for('admin.contact_edit'))
    
    return render_template('admin/contact/edit.html', contact=contact)


# --- Rute-rute Manajemen Komentar ---
@admin_bp.route('/photos/<int:photo_id>/comments')
@login_required
def photo_comments(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    comments = Comment.query.filter_by(photo_id=photo_id).order_by(Comment.timestamp.desc()).all()
    return render_template('admin/photos/comment_management.html', photo=photo, comments=comments)


@admin_bp.route('/comments/delete/<int:comment_id>', methods=['POST'])
@login_required
def comments_delete(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    photo_id = comment.photo_id
    db.session.delete(comment)
    db.session.commit()
    flash('Komentar berhasil dihapus.', 'success')
    return redirect(url_for('admin.photo_comments', photo_id=photo_id))