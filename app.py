"""
Urban Infrastructure Data Portal
Manages structured information about city infrastructure assets:
roads, utilities, and public facilities. CRUD + dashboard overview.
"""
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///infrastructure.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Asset categories and statuses for validation and UI
ASSET_TYPES = ['Road', 'Utility', 'Public Facility']
CONDITION_STATUSES = ['Good', 'Moderate', 'Poor']


# ----------------------------
# Database Model
# ----------------------------
class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # Road, Utility, Public Facility
    department = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    installation_date = db.Column(db.Date, nullable=False)
    condition_status = db.Column(db.String(20), nullable=False)
    last_inspection_date = db.Column(db.Date, nullable=False)
    notes = db.Column(db.Text, default='')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'department': self.department,
            'location': self.location,
            'installation_date': self.installation_date.isoformat() if self.installation_date else None,
            'condition_status': self.condition_status,
            'last_inspection_date': self.last_inspection_date.isoformat() if self.last_inspection_date else None,
            'notes': self.notes or '',
        }


with app.app_context():
    db.create_all()


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        return None


# ----------------------------
# Dashboard – infrastructure status overview
# ----------------------------
@app.route('/')
def dashboard():
    assets = Asset.query.all()
    total = len(assets)

    by_condition = {
        'Good': len([a for a in assets if a.condition_status == 'Good']),
        'Moderate': len([a for a in assets if a.condition_status == 'Moderate']),
        'Poor': len([a for a in assets if a.condition_status == 'Poor']),
    }

    by_type = {
        'Road': len([a for a in assets if a.type == 'Road']),
        'Utility': len([a for a in assets if a.type == 'Utility']),
        'Public Facility': len([a for a in assets if a.type == 'Public Facility']),
    }

    return render_template(
        'dashboard.html',
        total=total,
        by_condition=by_condition,
        by_type=by_type,
        assets=assets,
    )


# ----------------------------
# View All Assets (with filters)
# ----------------------------
@app.route('/assets')
def assets():
    query = Asset.query
    filter_type = request.args.get('type', '').strip()
    filter_condition = request.args.get('condition', '').strip()

    if filter_type:
        query = query.filter(Asset.type == filter_type)
    if filter_condition:
        query = query.filter(Asset.condition_status == filter_condition)

    assets_list = query.order_by(Asset.type, Asset.name).all()
    return render_template(
        'assets.html',
        assets=assets_list,
        filter_type=filter_type,
        filter_condition=filter_condition,
        asset_types=ASSET_TYPES,
        condition_statuses=CONDITION_STATUSES,
    )


# ----------------------------
# View Single Asset
# ----------------------------
@app.route('/asset/<int:id>')
def asset_detail(id):
    asset = Asset.query.get_or_404(id)
    return render_template('asset_detail.html', asset=asset)


# ----------------------------
# Add Asset
# ----------------------------
@app.route('/add', methods=['GET', 'POST'])
def add_asset():
    if request.method == 'POST':
        inst_date = _parse_date(request.form.get('installation_date'))
        insp_date = _parse_date(request.form.get('last_inspection_date'))
        if not inst_date or not insp_date:
            return render_template('add_asset.html', asset_types=ASSET_TYPES, condition_statuses=CONDITION_STATUSES, error='Invalid dates.')
        asset = Asset(
            name=request.form['name'].strip(),
            type=request.form['type'],
            department=request.form['department'].strip(),
            location=request.form['location'].strip(),
            installation_date=inst_date,
            condition_status=request.form['condition_status'],
            last_inspection_date=insp_date,
            notes=request.form.get('notes', '').strip(),
        )
        db.session.add(asset)
        db.session.commit()
        return redirect(url_for('asset_detail', id=asset.id))

    return render_template('add_asset.html', asset_types=ASSET_TYPES, condition_statuses=CONDITION_STATUSES)


# ----------------------------
# Edit Asset
# ----------------------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_asset(id):
    asset = Asset.query.get_or_404(id)

    if request.method == 'POST':
        inst_date = _parse_date(request.form.get('installation_date'))
        insp_date = _parse_date(request.form.get('last_inspection_date'))
        if not inst_date or not insp_date:
            return render_template('edit_asset.html', asset=asset, asset_types=ASSET_TYPES, condition_statuses=CONDITION_STATUSES, error='Invalid dates.')
        asset.name = request.form['name'].strip()
        asset.type = request.form['type']
        asset.department = request.form['department'].strip()
        asset.location = request.form['location'].strip()
        asset.installation_date = inst_date
        asset.condition_status = request.form['condition_status']
        asset.last_inspection_date = insp_date
        asset.notes = request.form.get('notes', '').strip()
        db.session.commit()
        return redirect(url_for('asset_detail', id=asset.id))

    return render_template('edit_asset.html', asset=asset, asset_types=ASSET_TYPES, condition_statuses=CONDITION_STATUSES)


# ----------------------------
# Delete Asset
# ----------------------------
@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete_asset(id):
    asset = Asset.query.get_or_404(id)
    db.session.delete(asset)
    db.session.commit()
    return redirect(url_for('assets'))


# ----------------------------
# Run Server
# ----------------------------
if __name__ == '__main__':
    import socket
    host = '0.0.0.0'  # listen on all interfaces so browser can connect
    port = 5000
    print('')
    print('  Urban Infrastructure Data Portal')
    print('  ---------------------------------')
    print(f'  Open in your browser:  http://127.0.0.1:{port}')
    print(f'  Or try:                 http://localhost:{port}')
    print('  ---------------------------------')
    print('  Press CTRL+C to stop the server.')
    print('')
    app.run(host=host, port=port, debug=True)
