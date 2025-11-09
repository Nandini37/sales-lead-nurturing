"""
Excel importer for loading CRM leads data into PostgreSQL
"""
import pandas as pd
from pathlib import Path
from typing import Optional
import logging
from datetime import datetime
from models.lead import Lead

logger = logging.getLogger(__name__)


class ExcelImporter:
    """Import CRM leads from Excel file to PostgreSQL"""
    
    @staticmethod
    def import_leads(
        file_path: str,
        sheet_name: Optional[str] = None,
        skip_rows: int = 0
    ) -> dict:
        """
        Import leads from Excel file
        
        Args:
            file_path: Path to Excel file
            sheet_name: Optional sheet name (defaults to first sheet)
            skip_rows: Number of rows to skip at the beginning
            
        Returns:
            Dict with import statistics
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Excel file not found: {file_path}")
        
        logger.info(f"Reading Excel file: {file_path}")
        
        # Read Excel file
        try:
            df = pd.read_excel(
                file_path,
                sheet_name=sheet_name,
                skiprows=skip_rows
            )
        except Exception as e:
            logger.error(f"Error reading Excel file: {e}")
            raise
        
        logger.info(f"Found {len(df)} rows in Excel file")
        
        # Column mapping (flexible to handle different column names)
        column_mapping = {
            'name': ['name', 'Name', 'NAME', 'lead_name', 'Lead Name'],
            'email': ['email', 'Email', 'EMAIL', 'email_address', 'Email Address'],
            'phone': ['phone', 'Phone', 'PHONE', 'phone_number', 'Phone Number', 'contact'],
            'project_enquired': ['project_enquired', 'Project Enquired', 'project', 'Project', 'project_name'],
            'budget': ['budget', 'Budget', 'BUDGET', 'budget_range'],
            'unit_type': ['unit_type', 'Unit Type', 'unit', 'Unit'],
            'lead_status': ['lead_status', 'Lead Status', 'status', 'Status'],
            'last_conversation_date': ['last_conversation_date', 'Last Conversation Date', 'conversation_date', 'last_contact'],
            'last_conversation_summary': ['last_conversation_summary', 'Last Conversation Summary', 'conversation_summary', 'notes', 'summary'],
            'family_size': ['family_size', 'Family Size', 'family'],
            'location_preference': ['location_preference', 'Location Preference', 'location'],
            'purchase_motive': ['purchase_motive', 'Purchase Motive', 'motive'],
            'financing_options': ['financing_options', 'Financing Options', 'financing'],
        }
        
        # Normalize column names
        normalized_df = ExcelImporter._normalize_columns(df, column_mapping)
        
        # Import leads
        imported = 0
        updated = 0
        errors = 0
        
        for idx, row in normalized_df.iterrows():
            try:
                result = ExcelImporter._import_single_lead(row)
                if result == 'created':
                    imported += 1
                elif result == 'updated':
                    updated += 1
            except Exception as e:
                logger.error(f"Error importing row {idx}: {e}")
                errors += 1
        
        stats = {
            'total_rows': len(df),
            'imported': imported,
            'updated': updated,
            'errors': errors
        }
        
        logger.info(f"Import completed: {stats}")
        return stats
    
    @staticmethod
    def _normalize_columns(df: pd.DataFrame, column_mapping: dict) -> pd.DataFrame:
        """Normalize column names to match model fields"""
        normalized = {}
        
        for model_field, possible_names in column_mapping.items():
            for col_name in df.columns:
                if col_name in possible_names:
                    normalized[model_field] = col_name
                    break
        
        # Rename columns
        df_normalized = df.rename(columns={v: k for k, v in normalized.items()})
        
        return df_normalized
    
    @staticmethod
    def _import_single_lead(row: pd.Series) -> str:
        """
        Import a single lead row
        
        Returns:
            'created' or 'updated'
        """
        # Extract email (required field)
        email = row.get('email', '').strip()
        if not email:
            raise ValueError("Email is required")
        
        # Parse date if present
        last_conversation_date = None
        if 'last_conversation_date' in row and pd.notna(row['last_conversation_date']):
            date_val = row['last_conversation_date']
            if isinstance(date_val, str):
                try:
                    last_conversation_date = datetime.strptime(date_val, '%Y-%m-%d').date()
                except:
                    try:
                        last_conversation_date = pd.to_datetime(date_val).date()
                    except:
                        pass
            elif hasattr(date_val, 'date'):
                last_conversation_date = date_val.date()
            elif isinstance(date_val, datetime):
                last_conversation_date = date_val.date()
        
        # Parse budget
        budget = None
        if 'budget' in row and pd.notna(row['budget']):
            try:
                budget = float(row['budget'])
            except (ValueError, TypeError):
                pass
        
        # Parse family_size
        family_size = None
        if 'family_size' in row and pd.notna(row['family_size']):
            try:
                family_size = int(row['family_size'])
            except (ValueError, TypeError):
                pass
        
        # Get or create lead
        lead, created = Lead.objects.get_or_create(
            email=email,
            defaults={
                'name': row.get('name', email.split('@')[0]).strip(),
                'phone': str(row.get('phone', ''))[:20] if pd.notna(row.get('phone')) else '',
                'project_enquired': row.get('project_enquired', '').strip()[:255] if pd.notna(row.get('project_enquired')) else None,
                'budget': budget,
                'unit_type': row.get('unit_type', '').strip()[:50] if pd.notna(row.get('unit_type')) else None,
                'lead_status': row.get('lead_status', 'Not Connected').strip()[:50] if pd.notna(row.get('lead_status')) else 'Not Connected',
                'last_conversation_date': last_conversation_date,
                'last_conversation_summary': str(row.get('last_conversation_summary', ''))[:10000] if pd.notna(row.get('last_conversation_summary')) else '',
                'family_size': family_size,
                'location_preference': str(row.get('location_preference', ''))[:255] if pd.notna(row.get('location_preference')) else '',
                'purchase_motive': str(row.get('purchase_motive', ''))[:10000] if pd.notna(row.get('purchase_motive')) else '',
                'financing_options': str(row.get('financing_options', ''))[:10000] if pd.notna(row.get('financing_options')) else '',
            }
        )
        
        if not created:
            # Update existing lead
            lead.name = row.get('name', lead.name).strip() if pd.notna(row.get('name')) else lead.name
            if pd.notna(row.get('phone')):
                lead.phone = str(row['phone'])[:20]
            if pd.notna(row.get('project_enquired')):
                lead.project_enquired = row['project_enquired'].strip()[:255]
            if budget is not None:
                lead.budget = budget
            if pd.notna(row.get('unit_type')):
                lead.unit_type = row['unit_type'].strip()[:50]
            if pd.notna(row.get('lead_status')):
                lead.lead_status = row['lead_status'].strip()[:50]
            if last_conversation_date:
                lead.last_conversation_date = last_conversation_date
            if pd.notna(row.get('last_conversation_summary')):
                lead.last_conversation_summary = str(row['last_conversation_summary'])[:10000]
            if family_size is not None:
                lead.family_size = family_size
            if pd.notna(row.get('location_preference')):
                lead.location_preference = str(row['location_preference'])[:255]
            if pd.notna(row.get('purchase_motive')):
                lead.purchase_motive = str(row['purchase_motive'])[:10000]
            if pd.notna(row.get('financing_options')):
                lead.financing_options = str(row['financing_options'])[:10000]
            
            lead.save()
            return 'updated'
        
        return 'created'

