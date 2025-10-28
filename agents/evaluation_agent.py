import google.generativeai as genai
import os
import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class EvaluationAgent:
    """Agent responsible for evaluating answers using Gemini AI"""
    
    def __init__(self):
        self.name = "EvaluationAgent"
        
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        logger.info(f"{self.name} initialized with Gemini API")
    
    def evaluate_answers(self, student_answers: Dict, answer_key: Dict, subject_context: str = ""):
        """
        Evaluate student answers against the answer key using Gemini AI
        """
        try:
            evaluation_results = {}
            total_score = 0
            max_possible_score = len(answer_key)
            
            for question_id in answer_key.keys():
                if question_id in student_answers:
                    student_answer = student_answers[question_id]['text']
                    correct_answer = answer_key[question_id]['text']
                    
                    # Evaluate individual answer
                    result = self._evaluate_single_answer(
                        question_id, 
                        student_answer, 
                        correct_answer, 
                        subject_context
                    )
                    
                    evaluation_results[question_id] = result
                    total_score += result['score']
                else:
                    # Missing answer
                    evaluation_results[question_id] = {
                        'score': 0,
                        'max_score': 1,
                        'feedback': 'Answer not provided',
                        'status': 'missing'
                    }
            
            # Calculate overall statistics
            percentage = (total_score / max_possible_score) * 100 if max_possible_score > 0 else 0
            
            return {
                'individual_results': evaluation_results,
                'total_score': total_score,
                'max_possible_score': max_possible_score,
                'percentage': percentage,
                'grade': self._calculate_grade(percentage),
                'summary': self._generate_summary(evaluation_results, percentage)
            }
            
        except Exception as e:
            logger.error(f"Error in answer evaluation: {str(e)}")
            raise
    
    def _evaluate_single_answer(self, question_id: str, student_answer: str, correct_answer: str, subject_context: str):
        """
        Evaluate a single answer using Gemini AI
        """
        try:
            prompt = self._create_evaluation_prompt(
                question_id, student_answer, correct_answer, subject_context
            )
            
            response = self.model.generate_content(prompt)
            
            # Parse the response to extract score and feedback
            result = self._parse_evaluation_response(response.text)
            
            return result
            
        except Exception as e:
            logger.error(f"Error evaluating answer for {question_id}: {str(e)}")
            return {
                'score': 0,
                'max_score': 1,
                'feedback': f'Evaluation error: {str(e)}',
                'status': 'error'
            }
    
    def _create_evaluation_prompt(self, question_id: str, student_answer: str, correct_answer: str, subject_context: str):
        """
        Create a prompt for Gemini AI to evaluate the answer
        """
        prompt = f"""
You are an expert teacher evaluating student answers. Please evaluate the following answer:

Question ID: {question_id}
Subject Context: {subject_context if subject_context else "General"}

Correct Answer: {correct_answer}
Student Answer: {student_answer}

Please evaluate the student's answer and provide:
1. A score from 0 to 1 (where 1 is completely correct)
2. Detailed feedback explaining the evaluation
3. Status: 'correct', 'partial', 'incorrect', or 'unclear'

Consider:
- Semantic similarity (same meaning, different words)
- Partial credit for partially correct answers
- Common spelling mistakes in handwritten text
- Mathematical equivalence (if applicable)
- Key concepts covered

Format your response as:
SCORE: [0.0 to 1.0]
STATUS: [correct/partial/incorrect/unclear]
FEEDBACK: [Your detailed feedback]
"""
        return prompt
    
    def _parse_evaluation_response(self, response_text: str):
        """
        Parse Gemini AI response to extract structured evaluation data
        """
        try:
            lines = response_text.strip().split('\n')
            
            score = 0.0
            status = 'unclear'
            feedback = 'No feedback provided'
            
            for line in lines:
                line = line.strip()
                if line.startswith('SCORE:'):
                    try:
                        score = float(line.split(':', 1)[1].strip())
                        score = max(0.0, min(1.0, score))  # Clamp between 0 and 1
                    except ValueError:
                        score = 0.0
                elif line.startswith('STATUS:'):
                    status = line.split(':', 1)[1].strip().lower()
                elif line.startswith('FEEDBACK:'):
                    feedback = line.split(':', 1)[1].strip()
            
            return {
                'score': score,
                'max_score': 1,
                'feedback': feedback,
                'status': status
            }
            
        except Exception as e:
            logger.error(f"Error parsing evaluation response: {str(e)}")
            return {
                'score': 0,
                'max_score': 1,
                'feedback': f'Parsing error: {str(e)}',
                'status': 'error'
            }
    
    def _calculate_grade(self, percentage: float):
        """
        Calculate letter grade based on percentage
        """
        if percentage >= 90:
            return 'A'
        elif percentage >= 80:
            return 'B'
        elif percentage >= 70:
            return 'C'
        elif percentage >= 60:
            return 'D'
        else:
            return 'F'
    
    def _generate_summary(self, evaluation_results: Dict, percentage: float):
        """
        Generate a summary of the evaluation
        """
        total_questions = len(evaluation_results)
        correct_count = sum(1 for result in evaluation_results.values() if result['status'] == 'correct')
        partial_count = sum(1 for result in evaluation_results.values() if result['status'] == 'partial')
        incorrect_count = sum(1 for result in evaluation_results.values() if result['status'] == 'incorrect')
        missing_count = sum(1 for result in evaluation_results.values() if result['status'] == 'missing')
        
        summary = f"""
Evaluation Summary:
- Total Questions: {total_questions}
- Correct Answers: {correct_count}
- Partial Credit: {partial_count}
- Incorrect Answers: {incorrect_count}
- Missing Answers: {missing_count}
- Overall Score: {percentage:.1f}%
"""
        
        return summary.strip()
    
    def analyze_handwriting_quality(self, ocr_results: Dict):
        """
        Analyze the quality of handwriting based on OCR confidence scores
        """
        try:
            confidences = [result['confidence'] for result in ocr_results.values() if 'confidence' in result]
            
            if not confidences:
                return {
                    'average_confidence': 0.0,
                    'quality_rating': 'Unknown',
                    'recommendations': ['Unable to analyze handwriting quality']
                }
            
            avg_confidence = sum(confidences) / len(confidences)
            
            if avg_confidence >= 0.8:
                quality_rating = 'Excellent'
                recommendations = ['Handwriting is very clear and legible']
            elif avg_confidence >= 0.6:
                quality_rating = 'Good'
                recommendations = ['Handwriting is generally clear', 'Minor improvements in letter formation could help']
            elif avg_confidence >= 0.4:
                quality_rating = 'Fair'
                recommendations = [
                    'Handwriting could be clearer',
                    'Focus on consistent letter spacing',
                    'Ensure letters are properly formed'
                ]
            else:
                quality_rating = 'Poor'
                recommendations = [
                    'Handwriting needs significant improvement',
                    'Practice writing more slowly and carefully',
                    'Focus on letter formation and spacing',
                    'Consider using lined paper for better alignment'
                ]
            
            return {
                'average_confidence': avg_confidence,
                'quality_rating': quality_rating,
                'recommendations': recommendations
            }
            
        except Exception as e:
            logger.error(f"Error analyzing handwriting quality: {str(e)}")
            return {
                'average_confidence': 0.0,
                'quality_rating': 'Error',
                'recommendations': [f'Analysis failed: {str(e)}']
            }