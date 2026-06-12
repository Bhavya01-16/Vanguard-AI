"""Initial migration

Revision ID: 0001_initial
Revises: 
Create Date: 2026-06-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # We must create the vector extension first
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    
    op.create_table(
        'cameras',
        sa.Column('camera_id', sa.String(), nullable=False),
        sa.Column('camera_name', sa.String(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('location', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('camera_id')
    )
    op.create_index(op.f('ix_cameras_camera_id'), 'cameras', ['camera_id'], unique=False)
    
    op.create_table(
        'videos',
        sa.Column('video_id', sa.String(), nullable=False),
        sa.Column('camera_id', sa.String(), nullable=True),
        sa.Column('upload_time', sa.DateTime(), nullable=True),
        sa.Column('file_path', sa.String(), nullable=False),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['camera_id'], ['cameras.camera_id'], ),
        sa.PrimaryKeyConstraint('video_id')
    )
    op.create_index(op.f('ix_videos_video_id'), 'videos', ['video_id'], unique=False)
    
    op.create_table(
        'tracks',
        sa.Column('track_id', sa.String(), nullable=False),
        sa.Column('camera_id', sa.String(), nullable=True),
        sa.Column('video_id', sa.String(), nullable=True),
        sa.Column('object_type', sa.String(), nullable=False),
        sa.Column('start_time', sa.DateTime(), nullable=True),
        sa.Column('end_time', sa.DateTime(), nullable=True),
        sa.Column('frames_seen', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['camera_id'], ['cameras.camera_id'], ),
        sa.ForeignKeyConstraint(['video_id'], ['videos.video_id'], ),
        sa.PrimaryKeyConstraint('track_id')
    )
    op.create_index(op.f('ix_tracks_track_id'), 'tracks', ['track_id'], unique=False)
    
    op.create_table(
        'movement_history',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('global_person_id', sa.String(), nullable=True),
        sa.Column('camera_id', sa.String(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['camera_id'], ['cameras.camera_id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_movement_history_global_person_id'), 'movement_history', ['global_person_id'], unique=False)
    op.create_index(op.f('ix_movement_history_id'), 'movement_history', ['id'], unique=False)
    
    op.create_table(
        'reid_matches',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('global_person_id', sa.String(), nullable=True),
        sa.Column('track_id', sa.String(), nullable=True),
        sa.Column('embedding_vector', Vector(dim=512), nullable=True),
        sa.ForeignKeyConstraint(['track_id'], ['tracks.track_id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reid_matches_global_person_id'), 'reid_matches', ['global_person_id'], unique=False)
    op.create_index(op.f('ix_reid_matches_id'), 'reid_matches', ['id'], unique=False)

def downgrade() -> None:
    op.drop_index(op.f('ix_reid_matches_id'), table_name='reid_matches')
    op.drop_index(op.f('ix_reid_matches_global_person_id'), table_name='reid_matches')
    op.drop_table('reid_matches')
    op.drop_index(op.f('ix_movement_history_id'), table_name='movement_history')
    op.drop_index(op.f('ix_movement_history_global_person_id'), table_name='movement_history')
    op.drop_table('movement_history')
    op.drop_index(op.f('ix_tracks_track_id'), table_name='tracks')
    op.drop_table('tracks')
    op.drop_index(op.f('ix_videos_video_id'), table_name='videos')
    op.drop_table('videos')
    op.drop_index(op.f('ix_cameras_camera_id'), table_name='cameras')
    op.drop_table('cameras')
    op.execute("DROP EXTENSION IF EXISTS vector;")
