import pandas as pd
from typing import List, Dict, Any
from app.models.schemas import BatchProfile


class BatchProfiler:
    @staticmethod
    def profile_batch(records: List[Dict[str, Any]]) -> BatchProfile:
        if not records:
            return BatchProfile(
                row_count=0,
                column_count=0,
                completeness={},
                unique_counts={},
                numeric_stats={},
                top_values={},
                null_rates={}
            )
        
        df = pd.DataFrame(records)
        
        row_count = len(df)
        column_count = len(df.columns)
        
        completeness = {}
        unique_counts = {}
        numeric_stats = {}
        top_values = {}
        null_rates = {}
        
        for col in df.columns:
            non_null_count = df[col].notna().sum()
            completeness[col] = (non_null_count / row_count) * 100 if row_count > 0 else 0
            null_rates[col] = ((row_count - non_null_count) / row_count) * 100 if row_count > 0 else 0
            
            unique_counts[col] = df[col].nunique()
            
            if pd.api.types.is_numeric_dtype(df[col]):
                numeric_stats[col] = {
                    "min": float(df[col].min()) if not df[col].isna().all() else 0.0,
                    "max": float(df[col].max()) if not df[col].isna().all() else 0.0,
                    "mean": float(df[col].mean()) if not df[col].isna().all() else 0.0,
                    "median": float(df[col].median()) if not df[col].isna().all() else 0.0,
                    "std": float(df[col].std()) if not df[col].isna().all() else 0.0,
                }
            
            value_counts = df[col].value_counts().head(5)
            top_values[col] = [(str(val), int(count)) for val, count in value_counts.items()]
        
        return BatchProfile(
            row_count=row_count,
            column_count=column_count,
            completeness=completeness,
            unique_counts=unique_counts,
            numeric_stats=numeric_stats,
            top_values=top_values,
            null_rates=null_rates
        )
