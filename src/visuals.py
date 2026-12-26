"""Executive visuals using farinam-lab 0.5.0 and Matplotlib."""
from pathlib import Path
import farinam_lab as fl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator

NAVY='#001638'
GOLD='#ffd12f'
BLUE='#164bff'
MUTED='#6b819d'
SOURCE='Reason & Result synthetic forecast benchmark'


def produce_charts(s, metrics, out_dir, show=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fl.setup_notebook(theme='light',dpi=145)
    paths = []
    def finish(g,name):
        fig = g.figure
        path = out_dir / name
        fig.savefig(path,dpi=180,bbox_inches='tight',facecolor='white')
        paths.append(path)
        if show:
            plt.show()
        plt.close(fig)
        return path

    g = fl.grid(1,1,size=(10.2,5.4)); ax = g(1)
    patterns = metrics['pattern_counts']
    labels = ['Both halves','First only','Second only','Neither']
    ax.bar(labels,[patterns[x] for x in labels],
           color=[BLUE,MUTED,MUTED,'#cbd4e1'],width=.63)
    ax.fl.setup(title='Only consistent winners enter the buying trial',
                subtitle='Number of products by split-half model advantage',
                source=SOURCE,show_marker='all',unit='products',decimals=0,
                y_lim=(0,max(patterns.values())*1.22),theme='light',
                bar_color={'Both halves':BLUE,'First only':MUTED,
                           'Second only':MUTED,'Neither':'#cbd4e1'})
    ax.yaxis.set_major_locator(MultipleLocator(5))
    insight = ax.fl.insights().to_markdown()
    finish(g,'01_trial_pattern.png')

    g = fl.grid(1,1,size=(9.0,6.6)); ax = g(1)
    f = s['units_of_MAE_improvement_first_39_origins']
    l = s['units_of_MAE_improvement_last_39_origins']
    for flag, color, label in [(False,MUTED,'Keep current rule'),(True,BLUE,'Shadow trial')]:
        m = s.both_win == flag
        ax.scatter(f[m],l[m],s=62,color=color,label=label,
                   edgecolors='white',linewidths=.65,alpha=.91)
    ax.axhline(0,color=NAVY,linewidth=1.2,alpha=.8)
    ax.axvline(0,color=NAVY,linewidth=1.2,alpha=.8)
    ax.set_xlabel('First 39 origins · MAE improvement (units)')
    ax.set_ylabel('Last 39 origins · MAE improvement (units)')
    ax.fl.setup(title='A positive gain is needed in both periods',
                subtitle='Blue: shadow trial · Grey: keep rule · Each dot represents one product',
                source=SOURCE,theme='light',show_marker='none',
                legend='auto',grid='both')
    finish(g,'02_split_half_scatter.png')

    g = fl.grid(1,1,size=(10.2,5.1)); ax = g(1)
    names = ['Full average wins','Both halves win']
    vals = [metrics['full_period_wins'],metrics['both_halves_wins']]
    ax.bar(names,vals,color=[MUTED,BLUE],width=.57)
    ax.fl.setup(title='The stability gate reduces the shortlist',
                subtitle=f"{metrics['excluded_by_consistency']} full-average winners do not clear both halves",
                source=SOURCE,show_marker='all',decimals=0,unit='products',
                y_lim=(0,metrics['products']*1.13),theme='light',
                bar_color={names[0]:MUTED,names[1]:BLUE})
    ax.yaxis.set_major_locator(MultipleLocator(5))
    finish(g,'03_shortlist_gate.png')

    g = fl.grid(1,1,size=(10,6.2)); ax = g(1)
    best = s[s.both_win].nlargest(10,'worst_half_gain').sort_values('worst_half_gain')
    labels = [f'Product {i:02d}' for i in best.product_index]
    ax.barh(labels,best.worst_half_gain,color=BLUE,height=.66)
    ax.set_xlabel('Smaller of the two MAE gains (units)')
    ax.fl.setup(title='Top 10 candidates by weakest-half gain',
                subtitle=f"Shown: 10 of {metrics['both_halves_wins']} consistent winners; not a profit ranking",
                source=SOURCE,show_marker='all',decimals=2,unit='units',
                theme='light',grid='x')
    finish(g,'04_robust_candidates.png')
    return paths, insight
