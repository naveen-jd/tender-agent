import logging
import re
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

from .models import (
    TenderDetails, TenderAnalysisRequest, TenderAnalysisResult,
    TenderValidationResult, TenderStatus, TenderCategory
)

logger = logging.getLogger(__name__)


class TenderAnalyzerAgent:
    """Agent for analyzing and validating tender information."""

    def __init__(self):
        self.validation_rules = self._load_validation_rules()

    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules for tender data."""

        return {
            'required_fields': [
                'title', 'tender_id', 'source', 'url', 'organization'
            ],
            'date_validations': {
                'closing_date': {
                    'not_in_past': True,
                    'reasonable_future': 365  # days
                },
                'published_date': {
                    'not_too_old': 365,  # days
                    'before_closing': True
                }
            },
            'value_validations': {
                'estimated_value': {
                    'reasonable_range': (1000, 1000000000)  # Min and max values
                },
                'tender_fee': {
                    'reasonable_range': (0, 100000)
                }
            },
            'text_validations': {
                'title': {
                    'min_length': 10,
                    'max_length': 500,
                    'not_generic': True
                },
                'description': {
                    'min_length': 50,
                    'max_length': 10000
                }
            }
        }

    async def analyze_tender(self, request: TenderAnalysisRequest) -> TenderAnalysisResult:
        """
        Analyze a tender based on the request.

        Args:
            request: TenderAnalysisRequest with tender data and analysis type

        Returns:
            TenderAnalysisResult with analysis findings
        """

        analysis_type = request.analysis_type
        tender = request.tender_data

        if analysis_type == "validate":
            result = self._validate_tender(tender)
        elif analysis_type == "score":
            result = self._score_tender_opportunity(tender)
        elif analysis_type == "categorize":
            result = self._categorize_tender(tender)
        elif analysis_type == "risk_assess":
            result = self._assess_risk(tender)
        else:
            result = {
                'error': f'Unsupported analysis type: {analysis_type}',
                'analysis_type': analysis_type
            }

        return TenderAnalysisResult(
            tender_id=tender.tender_id,
            analysis_type=analysis_type,
            result=result,
            confidence=self._calculate_confidence(result),
            recommendations=self._generate_recommendations(result, tender),
            metadata=request.context or {}
        )

    def _validate_tender(self, tender: TenderDetails) -> Dict[str, Any]:
        """Validate tender data completeness and accuracy."""

        validation_result = TenderValidationResult(
            is_valid=True,
            validation_score=100.0,
            issues_found=[],
            data_completeness=0.0,
            quality_score=0.0
        )

        # Check required fields
        missing_fields = []
        required_fields = self.validation_rules['required_fields']

        for field in required_fields:
            value = getattr(tender, field, None)
            if not value or (isinstance(value, str) and not value.strip()):
                missing_fields.append(field)
                validation_result.is_valid = False

        if missing_fields:
            validation_result.issues_found.append(f"Missing required fields: {', '.join(missing_fields)}")

        # Calculate data completeness
        total_fields = len([attr for attr in dir(tender) if not attr.startswith('_') and attr != 'timestamp'])
        filled_fields = sum(1 for attr in dir(tender)
                          if not attr.startswith('_') and attr != 'timestamp'
                          and getattr(tender, attr) is not None
                          and getattr(tender, attr) != "")

        validation_result.data_completeness = (filled_fields / total_fields) * 100

        # Validate dates
        date_issues = self._validate_dates(tender)
        validation_result.issues_found.extend(date_issues)

        # Validate values
        value_issues = self._validate_values(tender)
        validation_result.issues_found.extend(value_issues)

        # Validate text content
        text_issues = self._validate_text_content(tender)
        validation_result.issues_found.extend(text_issues)

        # Validate documents
        doc_issues = self._validate_documents(tender)
        validation_result.issues_found.extend(doc_issues)

        # Calculate overall validation score
        validation_result.validation_score = self._calculate_validation_score(validation_result)

        # Calculate quality score
        validation_result.quality_score = self._calculate_quality_score(tender)

        # Update is_valid based on critical issues
        critical_issues = [issue for issue in validation_result.issues_found
                          if any(keyword in issue.lower() for keyword in ['missing', 'invalid', 'error'])]

        if critical_issues:
            validation_result.is_valid = False

        return validation_result.dict()

    def _validate_dates(self, tender: TenderDetails) -> List[str]:
        """Validate date fields in tender."""

        issues = []

        now = datetime.now()

        # Closing date validation
        if tender.closing_date:
            if tender.closing_date < now:
                issues.append("Closing date is in the past")
            elif tender.closing_date > now + timedelta(days=365):
                issues.append("Closing date is too far in the future (>1 year)")
        else:
            issues.append("Closing date is missing")

        # Published date validation
        if tender.published_date:
            if tender.published_date > now:
                issues.append("Published date is in the future")
            elif tender.published_date < now - timedelta(days=365):
                issues.append("Published date is too old (>1 year)")

            # Check published before closing
            if tender.closing_date and tender.published_date > tender.closing_date:
                issues.append("Published date is after closing date")
        else:
            issues.append("Published date is missing")

        # Opening date validation
        if tender.opening_date and tender.closing_date:
            if tender.opening_date < tender.closing_date:
                issues.append("Opening date is before closing date")

        return issues

    def _validate_values(self, tender: TenderDetails) -> List[str]:
        """Validate monetary values in tender."""

        issues = []

        def parse_value(value_str: str) -> Optional[float]:
            """Parse monetary value string to float."""
            if not value_str:
                return None

            # Remove currency symbols and extract numbers
            clean_value = re.sub(r'[₹$€£,\s]', '', str(value_str).lower())

            # Handle lakh/crore
            multiplier = 1
            if 'lakh' in clean_value:
                multiplier = 100000
                clean_value = clean_value.replace('lakh', '')
            elif 'crore' in clean_value:
                multiplier = 10000000
                clean_value = clean_value.replace('crore', '')
            elif 'million' in clean_value:
                multiplier = 1000000
                clean_value = clean_value.replace('million', '')

            try:
                return float(clean_value) * multiplier
            except ValueError:
                return None

        # Validate estimated value
        if tender.estimated_value:
            est_value = parse_value(str(tender.estimated_value))
            if est_value:
                min_val, max_val = self.validation_rules['value_validations']['estimated_value']['reasonable_range']
                if not (min_val <= est_value <= max_val):
                    issues.append(f"Estimated value {est_value} seems unreasonable")
            else:
                issues.append("Estimated value format is invalid")
        else:
            issues.append("Estimated value is missing")

        # Validate tender fee
        if tender.tender_fee:
            fee_value = parse_value(str(tender.tender_fee))
            if fee_value:
                min_val, max_val = self.validation_rules['value_validations']['tender_fee']['reasonable_range']
                if not (min_val <= fee_value <= max_val):
                    issues.append(f"Tender fee {fee_value} seems unreasonable")

        return issues

    def _validate_text_content(self, tender: TenderDetails) -> List[str]:
        """Validate text content quality."""

        issues = []

        # Title validation
        if tender.title:
            title_len = len(tender.title.strip())
            min_len = self.validation_rules['text_validations']['title']['min_length']
            max_len = self.validation_rules['text_validations']['title']['max_length']

            if title_len < min_len:
                issues.append(f"Title is too short ({title_len} chars, minimum {min_len})")
            elif title_len > max_len:
                issues.append(f"Title is too long ({title_len} chars, maximum {max_len})")

            # Check for generic titles
            generic_words = ['tender', 'notice', 'work', 'supply', 'service']
            title_lower = tender.title.lower()
            if sum(1 for word in generic_words if word in title_lower) > 3:
                issues.append("Title appears too generic")
        else:
            issues.append("Title is missing")

        # Description validation
        if tender.description:
            desc_len = len(tender.description.strip())
            min_len = self.validation_rules['text_validations']['description']['min_length']
            max_len = self.validation_rules['text_validations']['description']['max_length']

            if desc_len < min_len:
                issues.append(f"Description is too short ({desc_len} chars, minimum {min_len})")
            elif desc_len > max_len:
                issues.append(f"Description is too long ({desc_len} chars, maximum {max_len})")

            # Check for meaningful content
            word_count = len(tender.description.split())
            if word_count < 20:
                issues.append("Description lacks sufficient detail")
        else:
            issues.append("Description is missing")

        return issues

    def _validate_documents(self, tender: TenderDetails) -> List[str]:
        """Validate tender documents."""

        issues = []

        if not tender.documents:
            issues.append("No documents attached to tender")
            return issues

        # Check for PDF documents
        pdf_count = sum(1 for doc in tender.documents if doc.file_type.lower() == 'pdf')
        if pdf_count == 0:
            issues.append("No PDF documents found (usually required for detailed tender info)")

        # Check document sizes (if available)
        for doc in tender.documents:
            if doc.size:
                # Basic size validation (rough check)
                if 'KB' in str(doc.size).upper():
                    size_kb = float(re.search(r'[\d.]+', str(doc.size)).group())
                    if size_kb < 10:
                        issues.append(f"Document '{doc.title}' is very small ({doc.size}) - may be incomplete")

        return issues

    def _calculate_validation_score(self, validation_result: TenderValidationResult) -> float:
        """Calculate overall validation score."""

        base_score = 100.0

        # Deduct for each issue
        issue_deductions = {
            'missing': 15,
            'invalid': 10,
            'error': 20,
            'too': 5,
            'unreasonable': 8,
            'generic': 5,
            'lacks': 5
        }

        for issue in validation_result.issues_found:
            issue_lower = issue.lower()
            for keyword, deduction in issue_deductions.items():
                if keyword in issue_lower:
                    base_score -= deduction
                    break
            else:
                base_score -= 3  # Default deduction

        # Boost for high completeness
        completeness_boost = validation_result.data_completeness / 10
        base_score += completeness_boost

        return max(0.0, min(100.0, base_score))

    def _calculate_quality_score(self, tender: TenderDetails) -> float:
        """Calculate data quality score."""

        score = 50.0  # Base score

        # Document quality
        if tender.documents:
            score += 15
            if any(doc.content for doc in tender.documents):
                score += 10  # PDFs were processed

        # Detail completeness
        detail_fields = ['eligibility_criteria', 'tender_fee', 'earnest_money_deposit', 'contact_info']
        filled_details = sum(1 for field in detail_fields if getattr(tender, field))
        score += (filled_details / len(detail_fields)) * 15

        # Date completeness and validity
        date_score = 0
        if tender.published_date:
            date_score += 5
        if tender.closing_date:
            date_score += 5
            if tender.closing_date > datetime.now():
                date_score += 5  # Future closing date
        score += date_score

        return min(100.0, score)

    def _score_tender_opportunity(self, tender: TenderDetails) -> Dict[str, Any]:
        """Score tender as a business opportunity."""

        opportunity_score = {
            'overall_score': 0.0,
            'profitability_score': 0.0,
            'competition_score': 0.0,
            'urgency_score': 0.0,
            'complexity_score': 0.0,
            'breakdown': {}
        }

        # Profitability scoring
        profitability = 0.0
        if tender.estimated_value:
            # Higher value = higher potential profitability
            try:
                value = float(re.search(r'[\d,]+(?:\.\d+)?', str(tender.estimated_value)).group().replace(',', ''))
                if value > 10000000:  # > 1 crore
                    profitability = 80
                elif value > 1000000:  # > 10 lakh
                    profitability = 60
                elif value > 100000:  # > 1 lakh
                    profitability = 40
                else:
                    profitability = 20
            except:
                profitability = 30

        opportunity_score['profitability_score'] = profitability

        # Competition scoring (inverse of how specific requirements are)
        competition = 50  # Default medium competition

        if tender.eligibility_criteria:
            criteria_text = tender.eligibility_criteria.lower()
            restrictive_terms = ['experience', 'turnover', 'certification', 'license']
            restrictive_count = sum(1 for term in restrictive_terms if term in criteria_text)

            if restrictive_count >= 3:
                competition = 30  # High barriers = less competition
            elif restrictive_count >= 1:
                competition = 50  # Medium barriers
            else:
                competition = 70  # Low barriers = more competition

        opportunity_score['competition_score'] = competition

        # Urgency scoring based on time to closing
        urgency = 0.0
        if tender.closing_date:
            days_until = (tender.closing_date - datetime.now()).days
            if days_until < 0:
                urgency = 0  # Expired
            elif days_until <= 7:
                urgency = 90  # Very urgent
            elif days_until <= 30:
                urgency = 70  # Urgent
            elif days_until <= 90:
                urgency = 50  # Moderate
            else:
                urgency = 20  # Not urgent

        opportunity_score['urgency_score'] = urgency

        # Complexity scoring
        complexity = 50  # Default

        # Check title and description for complexity indicators
        text_content = (tender.title + " " + (tender.description or "")).lower()

        complex_indicators = ['engineering', 'construction', 'technical', 'specialized', 'expertise']
        simple_indicators = ['supply', 'service', 'maintenance', 'simple']

        complex_count = sum(1 for indicator in complex_indicators if indicator in text_content)
        simple_count = sum(1 for indicator in simple_indicators if indicator in text_content)

        if complex_count > simple_count:
            complexity = 80
        elif simple_count > complex_count:
            complexity = 30

        opportunity_score['complexity_score'] = complexity

        # Calculate overall score (weighted average)
        weights = {
            'profitability_score': 0.4,
            'competition_score': 0.2,
            'urgency_score': 0.2,
            'complexity_score': 0.2
        }

        overall = sum(opportunity_score[key] * weight for key, weight in weights.items())
        opportunity_score['overall_score'] = round(overall, 1)

        # Add breakdown explanation
        opportunity_score['breakdown'] = {
            'profitability': self._explain_score('profitability', profitability),
            'competition': self._explain_score('competition', competition),
            'urgency': self._explain_score('urgency', urgency),
            'complexity': self._explain_score('complexity', complexity)
        }

        return opportunity_score

    def _categorize_tender(self, tender: TenderDetails) -> Dict[str, Any]:
        """Categorize tender by type and sector."""

        text_content = (tender.title + " " + (tender.description or "")).lower()

        # Category mapping
        category_keywords = {
            TenderCategory.CONSTRUCTION: [
                'construction', 'building', 'civil', 'infrastructure', 'road', 'bridge',
                'highway', 'railway', 'airport', 'port', 'dam', 'canal'
            ],
            TenderCategory.ENERGY: [
                'power', 'energy', 'electricity', 'solar', 'wind', 'thermal', 'hydro',
                'transmission', 'distribution', 'grid', 'battery', 'bess', 'renewable'
            ],
            TenderCategory.IT: [
                'software', 'it', 'computer', 'digital', 'technology', 'system',
                'network', 'data', 'automation', 'web', 'mobile', 'application'
            ],
            TenderCategory.HEALTHCARE: [
                'hospital', 'medical', 'health', 'pharmacy', 'clinic', 'doctor',
                'nursing', 'patient', 'treatment', 'equipment', 'pharmaceutical'
            ],
            TenderCategory.EDUCATION: [
                'school', 'college', 'university', 'education', 'training', 'student',
                'academic', 'curriculum', 'library', 'laboratory'
            ],
            TenderCategory.MANUFACTURING: [
                'manufacture', 'production', 'factory', 'industrial', 'equipment',
                'machinery', 'supply', 'procurement', 'material'
            ],
            TenderCategory.SERVICES: [
                'service', 'consulting', 'maintenance', 'repair', 'support',
                'facility', 'management', 'operation', 'cleaning'
            ]
        }

        # Find best matching category
        best_category = TenderCategory.OTHER
        max_matches = 0

        for category, keywords in category_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in text_content)
            if matches > max_matches:
                max_matches = matches
                best_category = category

        return {
            'primary_category': best_category.value,
            'confidence': min(100, max_matches * 20),  # Rough confidence score
            'matched_keywords': [
                keyword for keyword in category_keywords[best_category]
                if keyword in text_content
            ][:5]  # Top 5 matches
        }

    def _assess_risk(self, tender: TenderDetails) -> Dict[str, Any]:
        """Assess risk factors for the tender."""

        risk_assessment = {
            'overall_risk': 'medium',
            'risk_score': 50,  # 0-100 scale
            'risk_factors': [],
            'mitigation_suggestions': []
        }

        # Time risk
        if tender.closing_date:
            days_until = (tender.closing_date - datetime.now()).days
            if days_until < 7:
                risk_assessment['risk_factors'].append('Very short timeline')
                risk_assessment['mitigation_suggestions'].append('Consider if you can meet the deadline')
                risk_assessment['risk_score'] += 30
            elif days_until < 30:
                risk_assessment['risk_factors'].append('Short timeline')
                risk_assessment['risk_score'] += 15

        # Financial risk
        if tender.estimated_value:
            try:
                value = float(re.search(r'[\d,]+(?:\.\d+)?', str(tender.estimated_value)).group().replace(',', ''))
                if value > 50000000:  # > 5 crore
                    risk_assessment['risk_factors'].append('High value tender')
                    risk_assessment['mitigation_suggestions'].append('Ensure sufficient bonding capacity')
                    risk_assessment['risk_score'] += 20
            except:
                pass

        # Documentation risk
        if not tender.documents or not any(doc.content for doc in tender.documents):
            risk_assessment['risk_factors'].append('Limited documentation available')
            risk_assessment['mitigation_suggestions'].append('Request additional clarifications from tendering authority')
            risk_assessment['risk_score'] += 15

        # Eligibility risk
        if tender.eligibility_criteria:
            criteria_lower = tender.eligibility_criteria.lower()
            if any(term in criteria_lower for term in ['experience', 'turnover', 'certification']):
                risk_assessment['risk_factors'].append('Stringent eligibility criteria')
                risk_assessment['mitigation_suggestions'].append('Verify you meet all eligibility requirements')
                risk_assessment['risk_score'] += 10

        # Competition risk
        if tender.status == TenderStatus.CLOSED:
            risk_assessment['risk_factors'].append('Tender already closed')
            risk_assessment['risk_score'] += 50

        # Update overall risk level
        if risk_assessment['risk_score'] >= 80:
            risk_assessment['overall_risk'] = 'high'
        elif risk_assessment['risk_score'] >= 60:
            risk_assessment['overall_risk'] = 'medium'
        else:
            risk_assessment['overall_risk'] = 'low'

        return risk_assessment

    def _calculate_confidence(self, result: Dict[str, Any]) -> Optional[float]:
        """Calculate confidence score for analysis result."""

        if 'validation_score' in result:
            return result['validation_score']
        elif 'overall_score' in result:
            return result['overall_score']
        elif 'confidence' in result:
            return result['confidence']

        return None

    def _generate_recommendations(self, result: Dict[str, Any], tender: TenderDetails) -> List[str]:
        """Generate recommendations based on analysis result."""

        recommendations = []

        if 'issues_found' in result:
            issues = result['issues_found']
            for issue in issues:
                if 'missing' in issue.lower():
                    recommendations.append("Complete missing information before proceeding")
                elif 'date' in issue.lower():
                    recommendations.append("Verify all dates are correct and reasonable")
                elif 'value' in issue.lower():
                    recommendations.append("Clarify tender value and budget implications")
                elif 'document' in issue.lower():
                    recommendations.append("Download and review all tender documents carefully")

        if 'overall_score' in result and result['overall_score'] > 70:
            recommendations.append("This appears to be a good opportunity - consider bidding")
        elif 'overall_score' in result and result['overall_score'] < 40:
            recommendations.append("This opportunity may have high risk or low potential")

        if 'overall_risk' in result:
            risk_level = result['overall_risk']
            if risk_level == 'high':
                recommendations.append("High-risk tender - conduct thorough due diligence")
            elif risk_level == 'low':
                recommendations.append("Low-risk opportunity - suitable for new bidders")

        return recommendations[:5]  # Limit to 5 recommendations

    def _explain_score(self, score_type: str, score: float) -> str:
        """Provide explanation for a score."""

        if score_type == 'profitability':
            if score >= 80:
                return "High value tender with good profit potential"
            elif score >= 60:
                return "Moderate profit potential"
            elif score >= 40:
                return "Limited profit potential"
            else:
                return "Low profit potential"

        elif score_type == 'competition':
            if score >= 70:
                return "High competition expected"
            elif score >= 50:
                return "Moderate competition"
            else:
                return "Lower competition due to requirements"

        elif score_type == 'urgency':
            if score >= 80:
                return "Very urgent - immediate action required"
            elif score >= 60:
                return "Time-sensitive opportunity"
            elif score >= 30:
                return "Moderate timeline"
            else:
                return "Long timeline available"

        elif score_type == 'complexity':
            if score >= 70:
                return "Complex tender requiring specialized expertise"
            elif score >= 50:
                return "Moderate complexity"
            else:
                return "Straightforward tender"

        return f"Score: {score}"

