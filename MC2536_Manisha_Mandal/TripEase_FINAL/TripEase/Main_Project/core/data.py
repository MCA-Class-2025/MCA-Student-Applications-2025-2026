from pathlib import Path
import pandas as pd
import numpy as np

REQUIRED_COLUMNS = [
    'destination_id','destination','country','currency','lat','lon','item_type','item_id','name',
    'category','subcategory','rating','price_per_person','price_unit','avg_duration_hours','tags','address','source'
]

NUMERIC = ['lat','lon','rating','price_per_person','avg_duration_hours']

def resolve_dataset_path(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else Path(__file__).resolve().parents[1] / p

def load_dataset(path: str) -> pd.DataFrame:
    p = resolve_dataset_path(path)
    if not p.exists(): raise FileNotFoundError(f'Dataset not found: {p}')
    if p.suffix.lower() in {'.xlsx','.xls'}: df = pd.read_excel(p)
    else: df = pd.read_csv(p)
    return clean_dataset(df)

def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in REQUIRED_COLUMNS:
        if col not in df.columns: df[col] = np.nan
    df = df[REQUIRED_COLUMNS + [c for c in df.columns if c not in REQUIRED_COLUMNS]]
    for c in NUMERIC: df[c] = pd.to_numeric(df[c], errors='coerce')
    for c in ['destination_id','destination','country','currency','item_type','item_id','name','category','subcategory','price_unit','tags','address','source']:
        df[c] = df[c].fillna('').astype(str).str.strip()
    # Normalize item types because the planner and analytics use lowercase labels.
    df['item_type'] = df['item_type'].str.casefold()
    df['rating'] = df['rating'].fillna(0).clip(0, 5)
    df['price_per_person'] = df['price_per_person'].fillna(0).clip(lower=0)
    df['avg_duration_hours'] = df['avg_duration_hours'].fillna(1.0).clip(lower=0.25)
    # Preserve unknown coordinates as NaN; zero is not a valid fallback location.
    df = df.drop_duplicates(subset=['item_id','name'], keep='last').reset_index(drop=True)
    return df

def normalize_for_fusion(df: pd.DataFrame, source_name: str) -> pd.DataFrame:
    x = clean_dataset(df)
    x['source'] = source_name
    x['name_key'] = x['name'].str.lower().str.replace(r'[^a-z0-9]+','',regex=True)
    x['destination_key'] = x['destination'].str.lower().str.strip()
    return x

def fuse_dataset(base: pd.DataFrame, api_frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Union records, then reconcile records with a deterministic multi-key match.

    Matching priority: item_id -> destination+name_key+item_type -> name_key+item_type.
    The surviving record keeps the most informative non-null values and a combined source list.
    """
    frames=[normalize_for_fusion(base, 'User Dataset')]
    for frame in api_frames:
        if frame is not None and not frame.empty: frames.append(normalize_for_fusion(frame, frame['source'].iloc[0] if 'source' in frame.columns else 'API'))
    combined=pd.concat(frames, ignore_index=True, sort=False)
    combined['item_id']=combined['item_id'].replace('', np.nan)
    combined['match_key']=combined['item_id']
    fallback=(combined['destination_key'].fillna('')+'|'+combined['name_key'].fillna('')+'|'+combined['item_type'].fillna(''))
    combined['match_key']=combined['match_key'].fillna(fallback)
    # Prefer user data when the same entity appears in an API response, while preserving API fields.
    combined['_priority']=combined['source'].eq('User Dataset').astype(int)
    combined=combined.sort_values(['match_key','_priority'], ascending=[True,False])
    rows=[]
    for _, group in combined.groupby('match_key', dropna=False):
        row={}
        for col in REQUIRED_COLUMNS:
            vals=group[col]
            nonempty=vals[(vals.notna()) & (vals.astype(str).str.strip()!='')]
            row[col]=nonempty.iloc[0] if not nonempty.empty else np.nan
        sources=sorted(set(group['source'].dropna().astype(str)))
        row['source']=' + '.join(sources)
        row['source_count']=len(sources)
        rows.append(row)
    out=pd.DataFrame(rows)
    return clean_dataset(out)

def export_dataframe(df: pd.DataFrame, path: str, fmt: str='xlsx') -> Path:
    p=Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if fmt=='xlsx': df.to_excel(p, index=False)
    else: df.to_csv(p, index=False)
    return p
