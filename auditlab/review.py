"""Append-only local SQLite human-review records; model evidence stays immutable."""
import json
import sqlite3
from datetime import datetime, timezone
from .data import ROOT

def connect(path=None):
    db=sqlite3.connect(path or ROOT/'data/reviews.sqlite3')
    db.execute('CREATE TABLE IF NOT EXISTS reviews (sequence INTEGER PRIMARY KEY, decision_id TEXT NOT NULL UNIQUE, run_id TEXT NOT NULL, outcome TEXT NOT NULL, reviewer TEXT NOT NULL, rationale TEXT NOT NULL, recorded_at TEXT NOT NULL)')
    return db

def submit(db, decisions, decision_id, outcome, reviewer, rationale):
    decision=next((d for d in decisions if d['decision_id']==decision_id),None)
    if decision is None or not decision['queue_reason']: raise ValueError('Decision is not in the review queue')
    if outcome not in ['agree_with_flag','disagree_with_flag','needs_more_information']: raise ValueError('Invalid review outcome')
    if not isinstance(reviewer,str) or not isinstance(rationale,str) or not reviewer.strip() or len(reviewer)>100 or not 10<=len(rationale.strip())<=2000: raise ValueError('Reviewer and rationale (10-2000 characters) required')
    db.execute('INSERT INTO reviews(decision_id,run_id,outcome,reviewer,rationale,recorded_at) VALUES (?,?,?,?,?,?)',(decision_id,decision['run_id'],outcome,reviewer.strip(),rationale.strip(),datetime.now(timezone.utc).isoformat()))
    db.commit()

def export(db,run_id):
    db.row_factory=sqlite3.Row
    return [dict(row) for row in db.execute('SELECT * FROM reviews WHERE run_id=? ORDER BY sequence',(run_id,))]
