from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from werkzeug.utils import secure_filename
from app import db
from app.models import Candidate, Skill, Education, Experience
from app.utils.parser import ResumeParser
import os
import json

main_bp = Blueprint('main', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/upload', methods=['POST'])
def upload_resume():
    if 'resume' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('main.index'))
    
    file = request.files['resume']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('main.index'))
    
    if not allowed_file(file.filename):
        flash('Invalid file format. Please upload PDF or DOCX files.', 'error')
        return redirect(url_for('main.index'))
    
    try:
        filename = secure_filename(file.filename)
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Parse the resume
        parser = ResumeParser()
        parsed_data = parser.parse_resume(file_path)
        
        # Store in database
        candidate = Candidate(
            name=parsed_data.get('name', 'Unknown'),
            email=parsed_data.get('email', ''),
            phone=parsed_data.get('phone', ''),
            address=parsed_data.get('address', ''),
            summary=parsed_data.get('summary', '')
        )
        
        db.session.add(candidate)
        db.session.flush()  # Get the candidate ID
        
        # Store skills
        for skill_data in parsed_data.get('skills', []):
            skill = Skill(
                candidate_id=candidate.id,
                skill_name=skill_data.get('skill_name', ''),
                skill_level=skill_data.get('skill_level', '')
            )
            db.session.add(skill)
        
        # Store education
        for edu_data in parsed_data.get('education', []):
            education = Education(
                candidate_id=candidate.id,
                institution=edu_data.get('institution', ''),
                degree=edu_data.get('degree', ''),
                field_of_study=edu_data.get('field_of_study', ''),
                start_date=edu_data.get('start_date', ''),
                end_date=edu_data.get('end_date', ''),
                gpa=edu_data.get('gpa', '')
            )
            db.session.add(education)
        
        # Store experience
        for exp_data in parsed_data.get('experience', []):
            experience = Experience(
                candidate_id=candidate.id,
                company=exp_data.get('company', ''),
                title=exp_data.get('title', ''),
                start_date=exp_data.get('start_date', ''),
                end_date=exp_data.get('end_date', ''),
                description=exp_data.get('description', ''),
                location=exp_data.get('location', '')
            )
            db.session.add(experience)
        
        db.session.commit()
        
        # Clean up uploaded file
        os.remove(file_path)
        
        flash('Resume parsed and stored successfully!', 'success')
        return redirect(url_for('main.view_candidate', candidate_id=candidate.id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error processing resume: {str(e)}', 'error')
        return redirect(url_for('main.index'))

@main_bp.route('/candidate/<int:candidate_id>')
def view_candidate(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    return render_template('results.html', candidate=candidate)

@main_bp.route('/candidates')
def list_candidates():
    candidates = Candidate.query.order_by(Candidate.created_at.desc()).all()
    return render_template('candidates.html', candidates=candidates)

@main_bp.route('/api/candidates')
def api_candidates():
    candidates = Candidate.query.all()
    return jsonify([candidate.to_dict() for candidate in candidates])

@main_bp.route('/api/candidate/<int:candidate_id>')
def api_candidate(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    return jsonify(candidate.to_dict())

@main_bp.route('/search')
def search():
    query = request.args.get('q', '')
    if query:
        # Search in name, email, skills
        candidates = Candidate.query.filter(
            db.or_(
                Candidate.name.ilike(f'%{query}%'),
                Candidate.email.ilike(f'%{query}%'),
                Candidate.summary.ilike(f'%{query}%')
            )
        ).all()
        
        # Also search by skill
        skill_candidates = Candidate.query.join(Skill).filter(
            Skill.skill_name.ilike(f'%{query}%')
        ).all()
        
        # Combine and remove duplicates
        all_candidates = list(set(candidates + skill_candidates))
        return render_template('candidates.html', candidates=all_candidates, query=query)
    
    return redirect(url_for('main.list_candidates'))