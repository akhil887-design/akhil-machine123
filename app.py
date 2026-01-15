import streamlit as st
import PyPDF2
import re
import io
from collections import Counter
import plotly.graph_objects as go
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="AI Resume Scorer - SCMHRD",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for SCMHRD colors
st.markdown("""
<style>
    :root {
        --scmhrd-maroon: #8B0000;
        --scmhrd-red: #DC143C;
        --scmhrd-gold: #D4AF37;
        --scmhrd-white: #FFFFFF;
        --scmhrd-light-gold: #F5E6D3;
    }
    
    .main .block-container {
        padding-top: 2rem;
    }
    
    .stApp {
        background: linear-gradient(135deg, #FAFAFA 0%, #F5F5F5 100%);
    }
    
    h1 {
        color: #8B0000;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    h2 {
        color: #8B0000;
        font-weight: 600;
        border-bottom: 2px solid #D4AF37;
        padding-bottom: 0.5rem;
    }
    
    h3 {
        color: #DC143C;
        font-weight: 600;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(139, 0, 0, 0.3);
    }
    
    .match-score-container {
        text-align: center;
        padding: 2rem;
        background: white;
        border-radius: 12px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        margin: 2rem 0;
    }
    
    .score-value {
        font-size: 4rem;
        font-weight: 700;
        color: #8B0000;
        margin: 0;
    }
    
    .score-label {
        font-size: 1.2rem;
        color: #666;
        margin-top: 0.5rem;
    }
    
    .question-card {
        background: linear-gradient(135deg, #F5E6D3 0%, #FFFFFF 100%);
        border-left: 4px solid #D4AF37;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    .question-number {
        display: inline-block;
        background: #8B0000;
        color: white;
        width: 35px;
        height: 35px;
        border-radius: 50%;
        text-align: center;
        line-height: 35px;
        font-weight: 700;
        margin-right: 1rem;
    }
    
    .question-text {
        font-size: 1.05rem;
        color: #2C3E50;
        margin-bottom: 0.5rem;
        font-weight: 500;
    }
    
    .question-reason {
        font-size: 0.9rem;
        color: #7F8C8D;
        font-style: italic;
    }
    
    .header-container {
        background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
        color: white;
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
    }
    
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        opacity: 0.95;
    }
    
    .sidebar .stFileUploader {
        margin-top: 1rem;
    }
    
    .info-box {
        background: #F5E6D3;
        border-left: 4px solid #D4AF37;
        padding: 1rem;
        border-radius: 6px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def extract_text_from_pdf(pdf_file):
    """Extract text content from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_keywords(text):
    """Extract important keywords from text"""
    # Common skills and keywords
    skills_patterns = [
        r'\b(?:Python|Java|JavaScript|C\+\+|SQL|R|MATLAB|Excel|Tableau|Power BI)\b',
        r'\b(?:Machine Learning|AI|Data Science|Analytics|Statistics)\b',
        r'\b(?:Project Management|Leadership|Team Management|Strategy)\b',
        r'\b(?:MBA|B\.Tech|B\.E\.|M\.S\.|Ph\.D\.)\b',
        r'\b(?:\d+\+ years?|experience|experienced)\b',
        r'\b(?:Communication|Presentation|Problem Solving|Critical Thinking)\b',
    ]
    
    keywords = []
    text_lower = text.lower()
    
    for pattern in skills_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        keywords.extend(matches)
    
    # Extract education degrees
    education = re.findall(r'\b(?:Bachelor|Master|MBA|Ph\.D\.|B\.Tech|M\.Tech|B\.E\.|M\.E\.)\b', text, re.IGNORECASE)
    keywords.extend(education)
    
    # Extract years of experience
    experience_years = re.findall(r'\b\d+\+?\s*(?:years?|yrs?)\b', text, re.IGNORECASE)
    keywords.extend(experience_years)
    
    return list(set(keywords))

def calculate_match_score(resume_text, job_description):
    """Calculate match percentage between resume and job description"""
    resume_keywords = extract_keywords(resume_text)
    job_keywords = extract_keywords(job_description)
    
    # Convert to lowercase for comparison
    resume_keywords_lower = [kw.lower() for kw in resume_keywords]
    job_keywords_lower = [kw.lower() for kw in job_keywords]
    
    # Find matching keywords
    matching_keywords = set(resume_keywords_lower) & set(job_keywords_lower)
    
    # Calculate score based on keyword overlap
    if len(job_keywords_lower) == 0:
        return 0
    
    keyword_match_score = (len(matching_keywords) / len(set(job_keywords_lower))) * 100
    
    # Additional scoring based on text similarity
    resume_words = set(resume_text.lower().split())
    job_words = set(job_description.lower().split())
    
    # Remove common stop words
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'must', 'can'}
    resume_words = resume_words - stop_words
    job_words = job_words - stop_words
    
    word_overlap = len(resume_words & job_words)
    total_unique_job_words = len(job_words)
    
    if total_unique_job_words > 0:
        word_match_score = (word_overlap / total_unique_job_words) * 100
    else:
        word_match_score = 0
    
    # Weighted average: 60% keyword match, 40% word overlap
    final_score = (keyword_match_score * 0.6) + (word_match_score * 0.4)
    
    return min(100, max(0, round(final_score, 1)))

def identify_gaps(resume_text, job_description):
    """Identify gaps between resume and job description"""
    resume_keywords = set([kw.lower() for kw in extract_keywords(resume_text)])
    job_keywords = set([kw.lower() for kw in extract_keywords(job_description)])
    
    gaps = job_keywords - resume_keywords
    
    # Extract important requirements from job description
    requirements = []
    
    # Look for requirement patterns
    requirement_patterns = [
        r'(?:required|must have|essential|mandatory)[:\s]+([^\.]+)',
        r'(?:preferred|nice to have|desired)[:\s]+([^\.]+)',
        r'(?:looking for|seeking)[:\s]+([^\.]+)',
    ]
    
    for pattern in requirement_patterns:
        matches = re.findall(pattern, job_description, re.IGNORECASE)
        requirements.extend(matches)
    
    return list(gaps), requirements

def generate_interview_questions(resume_text, job_description):
    """Generate killer interview questions based on gaps"""
    gaps, requirements = identify_gaps(resume_text, job_description)
    
    questions = []
    
    # Question 1: Based on missing skills/technologies
    if gaps:
        top_gaps = list(gaps)[:3]
        gap_str = ', '.join(top_gaps)
        questions.append({
            'question': f"The job requires experience with {gap_str}. Can you walk me through a project where you've worked with similar technologies or skills?",
            'reason': f"Addresses missing skills: {gap_str}"
        })
    
    # Question 2: Based on experience level
    experience_match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)', job_description, re.IGNORECASE)
    resume_experience = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', resume_text, re.IGNORECASE)
    
    if experience_match:
        required_years = int(experience_match.group(1))
        if resume_experience:
            resume_years = max([int(m[0]) for m in resume_experience] if isinstance(resume_experience[0], tuple) else [int(resume_experience[0])])
            if resume_years < required_years:
                questions.append({
                    'question': f"This role typically requires {required_years}+ years of experience. How do you plan to bridge the experience gap and what unique value can you bring despite having less experience?",
                    'reason': f"Experience gap: {required_years} years required"
                })
    
    # Question 3: Based on specific requirements
    if requirements:
        req_text = requirements[0][:100] if requirements else "key requirements"
        questions.append({
            'question': f"One of the key requirements for this role is: '{req_text}'. Can you provide a specific example from your past experience that demonstrates your capability in this area?",
            'reason': "Addresses specific job requirement"
        })
    
    # Fill remaining slots with generic but relevant questions
    while len(questions) < 3:
        if len(questions) == 0:
            questions.append({
                'question': "What specific skills or experiences from your background do you believe make you a strong fit for this role, and how do they align with our requirements?",
                'reason': "General alignment question"
            })
        elif len(questions) == 1:
            questions.append({
                'question': "Can you describe a challenging project or situation where you had to quickly learn new skills or adapt to new requirements? How did you approach it?",
                'reason': "Learning agility and adaptability"
            })
        else:
            questions.append({
                'question': "What are the top 3 areas where you see yourself needing to grow or develop further to excel in this role?",
                'reason': "Self-awareness and growth mindset"
            })
    
    return questions[:3]

def analyze_skill_categories(resume_text, job_description):
    """Analyze skills across 5 categories and return scores (0-100)"""
    text_lower_resume = resume_text.lower()
    text_lower_job = job_description.lower()
    
    # Define keywords for each category
    categories = {
        'Strategic Thinking': {
            'keywords': ['strategy', 'strategic', 'planning', 'vision', 'roadmap', 'framework', 
                       'analysis', 'analytical', 'problem solving', 'critical thinking', 
                       'decision making', 'consulting', 'business case', 'scenario', 'forecast'],
            'resume_score': 0,
            'job_score': 0
        },
        'Technical Skills': {
            'keywords': ['python', 'java', 'javascript', 'sql', 'excel', 'tableau', 'power bi',
                       'machine learning', 'ai', 'data science', 'analytics', 'programming',
                       'software', 'technology', 'technical', 'coding', 'development', 'r', 'matlab'],
            'resume_score': 0,
            'job_score': 0
        },
        'Leadership': {
            'keywords': ['lead', 'leadership', 'team', 'manage', 'management', 'mentor', 'mentoring',
                       'coach', 'coaching', 'direct', 'supervise', 'oversee', 'responsible',
                       'initiative', 'drive', 'influence', 'stakeholder', 'cross-functional'],
            'resume_score': 0,
            'job_score': 0
        },
        'Communication': {
            'keywords': ['communication', 'present', 'presentation', 'presented', 'write', 'writing',
                       'written', 'speak', 'speaking', 'articulate', 'negotiate', 'negotiation',
                       'collaborate', 'collaboration', 'stakeholder', 'client', 'customer',
                       'report', 'reporting', 'documentation', 'document'],
            'resume_score': 0,
            'job_score': 0
        },
        'Industry Knowledge': {
            'keywords': ['industry', 'sector', 'domain', 'expertise', 'experience', 'knowledge',
                       'understanding', 'familiar', 'proficient', 'expert', 'specialist',
                       'certification', 'certified', 'accreditation', 'mba', 'degree', 'education'],
            'resume_score': 0,
            'job_score': 0
        }
    }
    
    # Calculate scores for each category
    for category, data in categories.items():
        keywords = data['keywords']
        
        # Count matches in resume
        resume_matches = sum(1 for kw in keywords if kw in text_lower_resume)
        resume_score = min(100, (resume_matches / len(keywords)) * 100 * 2)  # Scale up
        
        # Count matches in job description
        job_matches = sum(1 for kw in keywords if kw in text_lower_job)
        job_score = min(100, (job_matches / len(keywords)) * 100 * 2)  # Scale up
        
        categories[category]['resume_score'] = round(resume_score, 1)
        categories[category]['job_score'] = round(job_score, 1)
    
    return categories

def create_radar_chart(categories):
    """Create a Plotly radar chart comparing resume vs job requirements"""
    category_names = list(categories.keys())
    resume_scores = [categories[cat]['resume_score'] for cat in category_names]
    job_scores = [categories[cat]['job_score'] for cat in category_names]
    
    fig = go.Figure()
    
    # Add resume trace
    fig.add_trace(go.Scatterpolar(
        r=resume_scores + [resume_scores[0]],  # Close the polygon
        theta=category_names + [category_names[0]],
        fill='toself',
        name='Your Resume',
        line_color='#8B0000',
        fillcolor='rgba(139, 0, 0, 0.3)'
    ))
    
    # Add job requirements trace
    fig.add_trace(go.Scatterpolar(
        r=job_scores + [job_scores[0]],  # Close the polygon
        theta=category_names + [category_names[0]],
        fill='toself',
        name='Job Requirements',
        line_color='#D4AF37',
        fillcolor='rgba(212, 175, 55, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10),
                tickcolor='#666'
            ),
            angularaxis=dict(
                tickfont=dict(size=11, color='#8B0000'),
                rotation=90
            )
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=12)
        ),
        height=500,
        margin=dict(l=50, r=50, t=50, b=50),
        paper_bgcolor='white',
        plot_bgcolor='white'
    )
    
    return fig

def generate_gap_analysis(categories, resume_text, job_description):
    """Generate immediate fixes and long-term learning recommendations"""
    immediate_fixes = []
    long_term_learning = []
    
    # Analyze gaps for each category
    for category, data in categories.items():
        resume_score = data['resume_score']
        job_score = data['job_score']
        gap = job_score - resume_score
        
        if gap > 20:  # Significant gap
            if category == 'Strategic Thinking':
                immediate_fixes.append("Add strategic planning examples and frameworks to your resume")
                long_term_learning.append("Take courses in strategic management and business analysis")
            elif category == 'Technical Skills':
                immediate_fixes.append("Highlight specific technical tools and software you've used")
                long_term_learning.append("Enroll in technical certification programs relevant to the role")
            elif category == 'Leadership':
                immediate_fixes.append("Quantify leadership experiences (team size, projects led)")
                long_term_learning.append("Seek leadership opportunities in current role or volunteer work")
            elif category == 'Communication':
                immediate_fixes.append("Add examples of presentations, reports, or client interactions")
                long_term_learning.append("Join Toastmasters or take communication skills workshops")
            elif category == 'Industry Knowledge':
                immediate_fixes.append("Include industry-specific terminology and domain expertise")
                long_term_learning.append("Read industry publications and attend relevant conferences")
        elif gap > 10:  # Moderate gap
            if category == 'Strategic Thinking':
                immediate_fixes.append("Emphasize problem-solving and analytical achievements")
            elif category == 'Technical Skills':
                immediate_fixes.append("List specific technical skills more prominently")
            elif category == 'Leadership':
                immediate_fixes.append("Add more leadership and team collaboration examples")
            elif category == 'Communication':
                immediate_fixes.append("Highlight communication achievements and stakeholder management")
            elif category == 'Industry Knowledge':
                immediate_fixes.append("Showcase industry-specific experience and certifications")
    
    # Extract specific missing skills from job description
    gaps, requirements = identify_gaps(resume_text, job_description)
    if gaps:
        top_gaps = list(gaps)[:3]
        immediate_fixes.append(f"Add keywords: {', '.join(top_gaps)}")
        long_term_learning.append(f"Develop expertise in: {', '.join(top_gaps)}")
    
    # Ensure we have at least some recommendations
    if not immediate_fixes:
        immediate_fixes.append("Review and optimize resume formatting for ATS compatibility")
        immediate_fixes.append("Quantify achievements with specific metrics and numbers")
    
    if not long_term_learning:
        long_term_learning.append("Continue building domain expertise through projects and courses")
        long_term_learning.append("Network with professionals in your target industry")
    
    return immediate_fixes[:5], long_term_learning[:5]  # Limit to top 5 each

def create_mind_map_mermaid(immediate_fixes, long_term_learning):
    """Create a Mermaid mind map diagram"""
    # Clean text for Mermaid (remove special characters that might break the diagram)
    def clean_text(text, max_len=30):
        # Truncate and clean
        text = text[:max_len] if len(text) > max_len else text
        # Replace problematic characters
        text = text.replace('"', "'").replace('\n', ' ').replace(':', '-')
        return text.strip()
    
    fix1 = clean_text(immediate_fixes[0] if immediate_fixes else "Optimize resume")
    fix2 = clean_text(immediate_fixes[1] if len(immediate_fixes) > 1 else "Add keywords")
    fix3 = clean_text(immediate_fixes[2] if len(immediate_fixes) > 2 else "Enhance skills")
    
    learn1 = clean_text(long_term_learning[0] if long_term_learning else "Build expertise")
    learn2 = clean_text(long_term_learning[1] if len(long_term_learning) > 1 else "Develop skills")
    learn3 = clean_text(long_term_learning[2] if len(long_term_learning) > 2 else "Network & grow")
    
    mermaid_code = f"""```mermaid
mindmap
  root((Gap Analysis))
    Immediate Fixes
      Fix1
        {fix1}
      Fix2
        {fix2}
      Fix3
        {fix3}
    Long-term Learning
      Learning1
        {learn1}
      Learning2
        {learn2}
      Learning3
        {learn3}
```"""
    return mermaid_code

def main():
    # Header
    st.markdown("""
    <div class="header-container">
        <div class="header-title">📊 AI Resume Scorer</div>
        <div class="header-subtitle">Professional Resume Analysis & Interview Preparation</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for PDF Upload
    with st.sidebar:
        st.markdown("### 📄 Upload Resume")
        st.markdown("---")
        
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload your resume in PDF format (max 16MB)"
        )
        
        if uploaded_file is not None:
            st.success(f"✅ File uploaded: **{uploaded_file.name}**")
            st.info(f"📊 File size: {uploaded_file.size / 1024:.2f} KB")
        else:
            st.info("👆 Please upload your resume PDF")
        
        st.markdown("---")
        st.markdown("""
        <div class="info-box">
            <strong>💡 Tips:</strong><br>
            • Upload a well-formatted PDF resume<br>
            • Ensure text is selectable (not scanned image)<br>
            • Include relevant skills and experience
        </div>
        """, unsafe_allow_html=True)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📝 Job Description")
        job_description = st.text_area(
            "Paste the job description here (e.g., from McKinsey, HUL, or any company)...",
            height=400,
            placeholder="Enter the complete job description including requirements, responsibilities, and qualifications...",
            help="Paste the full job description for accurate matching"
        )
    
    with col2:
        st.markdown("### 🎯 Analysis Results")
        
        if uploaded_file is not None and job_description.strip():
            if st.button("🚀 Analyze Resume", type="primary", use_container_width=True):
                with st.spinner("Analyzing resume and generating insights..."):
                    # Extract text from PDF
                    resume_text = extract_text_from_pdf(uploaded_file)
                    
                    if resume_text.startswith("Error"):
                        st.error(f"❌ {resume_text}")
                    else:
                        # Calculate match score
                        match_score = calculate_match_score(resume_text, job_description)
                        
                        # Generate interview questions
                        interview_questions = generate_interview_questions(resume_text, job_description)
                        
                        # Analyze skill categories for gap analysis
                        skill_categories = analyze_skill_categories(resume_text, job_description)
                        
                        # Generate gap analysis
                        immediate_fixes, long_term_learning = generate_gap_analysis(skill_categories, resume_text, job_description)
                        
                        # Store results in session state
                        st.session_state['match_score'] = match_score
                        st.session_state['interview_questions'] = interview_questions
                        st.session_state['resume_text'] = resume_text
                        st.session_state['skill_categories'] = skill_categories
                        st.session_state['immediate_fixes'] = immediate_fixes
                        st.session_state['long_term_learning'] = long_term_learning
                        
                        st.rerun()
            
            # Display results if available
            if 'match_score' in st.session_state:
                st.markdown("---")
                
                # Match Score Display
                score = st.session_state['match_score']
                score_color = "#D4AF37" if score >= 70 else "#FF6B6B" if score >= 50 else "#8B0000"
                
                st.markdown(f"""
                <div class="match-score-container">
                    <div class="score-value" style="color: {score_color};">{score}%</div>
                    <div class="score-label">Match Score</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Progress bar
                st.progress(score / 100)
                
                # Score interpretation
                if score >= 70:
                    st.success("🎉 Excellent match! Your resume aligns well with the job requirements.")
                elif score >= 50:
                    st.warning("⚠️ Moderate match. Consider highlighting more relevant skills and experiences.")
                else:
                    st.error("📉 Low match. Review the interview questions below to identify areas for improvement.")
                
                # Interview Questions
                st.markdown("---")
                st.markdown("### 💼 Killer Interview Questions")
                st.markdown("*Based on identified gaps in your resume*")
                
                questions = st.session_state['interview_questions']
                for idx, q in enumerate(questions, 1):
                    st.markdown(f"""
                    <div class="question-card">
                        <span class="question-number">Q{idx}</span>
                        <span class="question-text">{q['question']}</span>
                        <div class="question-reason">💡 {q['reason']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Additional insights
                with st.expander("📊 View Resume Preview"):
                    st.text_area("Resume Text Preview", st.session_state['resume_text'][:1000] + "...", height=200, disabled=True)
        
        elif uploaded_file is None:
            st.info("👈 Please upload your resume PDF in the sidebar")
        elif not job_description.strip():
            st.info("👈 Please paste the job description in the left column")
        else:
            st.info("👆 Click 'Analyze Resume' to get started")
    
    # Gap Analysis Section (Full Width)
    if 'match_score' in st.session_state and 'skill_categories' in st.session_state:
        st.markdown("---")
        st.markdown("### 📈 Gap Analysis")
        st.markdown("*Compare your skills against job requirements*")
        
        # Create and display radar chart
        skill_categories = st.session_state['skill_categories']
        radar_fig = create_radar_chart(skill_categories)
        st.plotly_chart(radar_fig, use_container_width=True)
        
        # Display category breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Your Resume Scores")
            for category, data in skill_categories.items():
                score = data['resume_score']
                st.metric(category, f"{score}%")
        
        with col2:
            st.markdown("#### 🎯 Job Requirements")
            for category, data in skill_categories.items():
                score = data['job_score']
                gap = score - skill_categories[category]['resume_score']
                st.metric(category, f"{score}%", delta=f"Gap: {gap:.1f}%" if gap > 0 else "Met")
        
        # Mind Map Section
        st.markdown("---")
        st.markdown("### 🗺️ Action Plan Mind Map")
        
        immediate_fixes = st.session_state.get('immediate_fixes', [])
        long_term_learning = st.session_state.get('long_term_learning', [])
        
        # Create Mermaid mind map
        mermaid_diagram = create_mind_map_mermaid(immediate_fixes, long_term_learning)
        st.markdown(mermaid_diagram)
        
        # Detailed recommendations
        st.markdown("---")
        col3, col4 = st.columns(2)
        
        with col3:
            st.markdown("#### ⚡ Immediate Fixes")
            st.markdown("*Quick wins to improve your resume*")
            for idx, fix in enumerate(immediate_fixes, 1):
                st.markdown(f"""
                <div class="question-card">
                    <div class="question-number">{idx}</div>
                    <div class="question-text">{fix}</div>
                </div>
                """, unsafe_allow_html=True)
        
        with col4:
            st.markdown("#### 🎓 Long-term Learning")
            st.markdown("*Strategic development areas*")
            for idx, learning in enumerate(long_term_learning, 1):
                st.markdown(f"""
                <div class="question-card">
                    <div class="question-number">{idx}</div>
                    <div class="question-text">{learning}</div>
                </div>
                """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <p>AI Resume Scorer | Powered by SCMHRD Placement Analytics</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
