"""Estilo y pequeñas ayudas de presentación; el cálculo permanece en celdas y módulos."""
from IPython.display import HTML, Image, display
from io import BytesIO
import pandas as pd
import matplotlib.pyplot as plt

BLUE='#193f55'
TEAL='#11847e'
ORANGE='#d18a44'


def setup():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'figure.figsize':(10,4.4),
        'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':BLUE,'text.color':BLUE,
        'axes.titleweight':'bold','axes.titlesize':14,'axes.grid':True,'grid.alpha':.18,
        'figure.facecolor':'white','axes.facecolor':'white','savefig.bbox':'tight'})
    display(HTML('''<style>.nb-hero{background:linear-gradient(115deg,#123b43,#147e7b);padding:28px 32px;border-radius:14px;color:#fff;margin:10px 0 22px}.nb-hero small{letter-spacing:2px;font-weight:700;color:#b7e2dd}.nb-hero h1{font:700 29px system-ui!important;color:white!important;margin:12px 0}.nb-hero p{font:15px/1.5 system-ui;color:#e1f3f0;margin:0}.nb-cards{display:flex;gap:12px;flex-wrap:wrap;margin:12px 0 22px}.nb-card{flex:1;min-width:135px;border:1px solid #d6e4e7;padding:17px 20px;border-radius:11px;background:#f5fafa;font-family:system-ui;color:#244b57}.nb-card b{display:block;font-size:25px;margin-top:5px;color:#087e78}.nb-note{border-left:4px solid #d39348;background:#fff5e5;border-radius:5px;padding:13px 18px;color:#76511f;font:14px/1.5 system-ui;margin:16px 0}table{font-family:system-ui}thead th{background:#183e51!important;color:white!important}tbody tr:nth-child(even){background:#eff6f7}</style>'''))


def hero(label,title,description):
    display(HTML(f'<section class="nb-hero"><small>{label}</small><h1>{title}</h1><p>{description}</p></section>'))


def cards(values):
    display(HTML('<div class="nb-cards">'+''.join(f'<div class="nb-card">{label}<b>{value}</b></div>' for label,value in values.items())+'</div>'))


def note(text):display(HTML('<div class="nb-note">'+text+'</div>'))


def show_table(frame,formats=None):
    display(frame.style.format(formats or {},na_rep='-').set_table_styles([
        {'selector':'th','props':[('text-align','left'),('padding','10px')]},
        {'selector':'td','props':[('padding','9px 12px'),('text-align','left')]}]).hide(axis='index'))


def show_fig(fig):
    buffer=BytesIO()
    fig.savefig(buffer,format='png',dpi=140,bbox_inches='tight')
    display(Image(data=buffer.getvalue()))
    plt.close(fig)
