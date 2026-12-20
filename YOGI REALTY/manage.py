import click
from flask.cli import with_appcontext
from app import create_app, db
from app.models import Admin, SiteSetting

app = create_app()

@app.cli.command("create-admin")
@click.option("--username", prompt=True)
@click.password_option()
@with_appcontext
def create_admin(username, password):
    if Admin.query.filter_by(username=username).first():
        click.echo("That username already exists.")
        return
    admin = Admin(username=username)
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()
    click.echo("Admin account created.")

@app.cli.command("init-site-settings")
@with_appcontext
def init_site_settings():
    if not SiteSetting.query.first():
        db.session.add(SiteSetting())
        db.session.commit()
    click.echo("Site settings are ready.")
