from flask import Blueprint, jsonify, request
import os
import tempfile
import subprocess
import sys
from datetime import datetime
from openai import OpenAI

code_assistant_bp = Blueprint('code_assistant', __name__)

# Initialize OpenAI client
client = OpenAI(
    api_key=os.getenv('OPENAI_API_KEY'),
    base_url=os.getenv('OPENAI_API_BASE')
)

@code_assistant_bp.route('/code/generate', methods=['POST'])
def generate_code():
    """Generate code based on user requirements"""
    try:
        data = request.json
        description = data.get('description')
        language = data.get('language', 'python')
        style = data.get('style', 'clean')
        
        if not description:
            return jsonify({'error': 'Code description is required'}), 400
        
        # Create a specialized prompt for code generation
        prompt = f"""Generate {language} code for the following requirement:

{description}

Requirements:
- Write clean, well-commented code
- Follow {language} best practices
- Include error handling where appropriate
- Make the code {style} and readable
- Provide usage examples if applicable

Please provide only the code with minimal explanation."""

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are an expert software developer. Generate high-quality, production-ready code based on user requirements."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        generated_code = response.choices[0].message.content
        
        return jsonify({
            'description': description,
            'language': language,
            'code': generated_code,
            'style': style,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Code generation failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/explain', methods=['POST'])
def explain_code():
    """Explain what a piece of code does"""
    try:
        data = request.json
        code = data.get('code')
        language = data.get('language', 'auto-detect')
        
        if not code:
            return jsonify({'error': 'Code is required'}), 400
        
        prompt = f"""Explain the following code in detail:

```{language}
{code}
```

Please provide:
1. A brief summary of what the code does
2. Explanation of key components and logic
3. Any potential issues or improvements
4. How to use this code (if applicable)"""

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are an expert code reviewer and teacher. Explain code clearly and thoroughly."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.3
        )
        
        explanation = response.choices[0].message.content
        
        return jsonify({
            'code': code,
            'language': language,
            'explanation': explanation,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Code explanation failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/debug', methods=['POST'])
def debug_code():
    """Help debug code issues"""
    try:
        data = request.json
        code = data.get('code')
        error_message = data.get('error_message', '')
        language = data.get('language', 'python')
        
        if not code:
            return jsonify({'error': 'Code is required'}), 400
        
        prompt = f"""Help debug this {language} code:

```{language}
{code}
```

Error message (if any): {error_message}

Please provide:
1. Identification of the issue(s)
2. Explanation of why the error occurs
3. Fixed version of the code
4. Prevention tips for similar issues"""

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are an expert debugger. Help identify and fix code issues with clear explanations."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        debug_help = response.choices[0].message.content
        
        return jsonify({
            'original_code': code,
            'error_message': error_message,
            'language': language,
            'debug_help': debug_help,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Code debugging failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/optimize', methods=['POST'])
def optimize_code():
    """Optimize code for performance and readability"""
    try:
        data = request.json
        code = data.get('code')
        language = data.get('language', 'python')
        optimization_type = data.get('optimization_type', 'performance')
        
        if not code:
            return jsonify({'error': 'Code is required'}), 400
        
        prompt = f"""Optimize this {language} code for {optimization_type}:

```{language}
{code}
```

Please provide:
1. Optimized version of the code
2. Explanation of improvements made
3. Performance/readability benefits
4. Any trade-offs to consider"""

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are an expert code optimizer. Improve code quality while maintaining functionality."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        optimization_result = response.choices[0].message.content
        
        return jsonify({
            'original_code': code,
            'language': language,
            'optimization_type': optimization_type,
            'optimization_result': optimization_result,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Code optimization failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/execute', methods=['POST'])
def execute_code():
    """Execute Python code safely (limited functionality)"""
    try:
        data = request.json
        code = data.get('code')
        language = data.get('language', 'python')
        
        if not code:
            return jsonify({'error': 'Code is required'}), 400
        
        if language.lower() != 'python':
            return jsonify({'error': 'Only Python code execution is supported'}), 400
        
        # Basic security check - reject dangerous imports/operations
        dangerous_keywords = ['import os', 'import sys', 'import subprocess', 'exec(', 'eval(', '__import__', 'open(']
        for keyword in dangerous_keywords:
            if keyword in code:
                return jsonify({'error': f'Code execution blocked: contains potentially dangerous operation "{keyword}"'}), 400
        
        # Create a temporary file to execute the code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(code)
            temp_file_path = temp_file.name
        
        try:
            # Execute the code with timeout
            result = subprocess.run(
                [sys.executable, temp_file_path],
                capture_output=True,
                text=True,
                timeout=10  # 10 second timeout
            )
            
            output = result.stdout
            error = result.stderr
            return_code = result.returncode
            
            return jsonify({
                'code': code,
                'output': output,
                'error': error,
                'return_code': return_code,
                'execution_time': '< 10s',
                'timestamp': datetime.utcnow().isoformat()
            })
            
        except subprocess.TimeoutExpired:
            return jsonify({'error': 'Code execution timed out (10s limit)'}), 400
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
        
    except Exception as e:
        return jsonify({'error': f'Code execution failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/review', methods=['POST'])
def review_code():
    """Perform code review and provide suggestions"""
    try:
        data = request.json
        code = data.get('code')
        language = data.get('language', 'python')
        review_type = data.get('review_type', 'comprehensive')
        
        if not code:
            return jsonify({'error': 'Code is required'}), 400
        
        prompt = f"""Perform a {review_type} code review for this {language} code:

```{language}
{code}
```

Please provide:
1. Code quality assessment
2. Best practices compliance
3. Security considerations
4. Performance implications
5. Maintainability suggestions
6. Overall rating (1-10) with justification"""

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are a senior software engineer conducting a thorough code review. Be constructive and detailed."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        review_result = response.choices[0].message.content
        
        return jsonify({
            'code': code,
            'language': language,
            'review_type': review_type,
            'review_result': review_result,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Code review failed: {str(e)}'}), 500

@code_assistant_bp.route('/code/languages', methods=['GET'])
def supported_languages():
    """Get list of supported programming languages"""
    languages = {
        'python': 'Python',
        'javascript': 'JavaScript',
        'typescript': 'TypeScript',
        'java': 'Java',
        'cpp': 'C++',
        'c': 'C',
        'csharp': 'C#',
        'go': 'Go',
        'rust': 'Rust',
        'php': 'PHP',
        'ruby': 'Ruby',
        'swift': 'Swift',
        'kotlin': 'Kotlin',
        'scala': 'Scala',
        'r': 'R',
        'sql': 'SQL',
        'html': 'HTML',
        'css': 'CSS',
        'bash': 'Bash/Shell'
    }
    
    return jsonify({
        'languages': languages,
        'execution_supported': ['python'],
        'default': 'python'
    })

