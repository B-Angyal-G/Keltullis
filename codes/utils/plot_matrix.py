import numpy as np
from numpy.typing import NDArray
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap



def plot_matrix( matrix : list[list[int]] | NDArray[np.int32],
                start : int, step : int, c : float,
                output_dir : Path = None, filename : str = None, show : bool = False):

    matrix = np.asarray(matrix)
    rows, cols = matrix.shape

    if filename == None:
        filename = 'result_matrix_' + str(start) + '_' + str( (rows) * step ) + '_fig.png'

    # Kétszínű csempék: 0 = első játékos nyert (kék), 1 = második játékos nyert (narancssárga)
    # cmap = ListedColormap(['#1a80bb', '#ea801c'])

    fig, ax = plt.subplots(figsize=(10, 10))
    im = ax.imshow(matrix, cmap='cividis', vmin=0, vmax=1, interpolation='nearest', aspect='equal', origin='lower')

    # Színskála felül
    cbar = fig.colorbar(im, ax=ax, location='top', fraction=0.046, pad=0.04, shrink=0.65, anchor=(0.2, 0.5))
    cbar.set_label('0 = kezdőjátékos győz, 1 = kezdőjátékos veszít', fontsize=16, labelpad=12)


    # c paraméter kiíratása
    print(c)
    ax.text( 1.0, 1.07, f"c = {c}", transform=ax.transAxes, ha='right', va='center', fontsize=12, bbox=dict(boxstyle='round,pad=0.4', facecolor='#f0f0f0', edgecolor='gray') )

    # Fő beosztások (major ticks)
    ax.set_xticks(np.arange(cols))
    ax.set_yticks(np.arange(rows))

    # Tengelybeosztás
    x_labels = np.arange(start, start + cols * step, step)
    y_labels = np.arange(start, start + rows * step, step)
    ax.set_xticklabels(x_labels, fontsize=16)
    ax.set_yticklabels(y_labels, fontsize=16)

    # Rácsozás
    ax.set_xticks(np.arange(-0.5, cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, rows, 1), minor=True)

    # Rács kirajzolása
    ax.grid(which='minor', color='black', linestyle='-', linewidth=0.6)
    ax.tick_params(which='minor', bottom=False, left=False)

    # Tengelyfeliratok
    ax.set_xlabel('Első játékos (tanítás itrációszáma)', fontsize=22, labelpad=12)
    ax.set_ylabel('Második játékos (tanítás itrációszáma)', fontsize=22, labelpad=12)

    plt.tight_layout()

    # Mentés
    if Path != None:
        save_dir = Path(output_dir)
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path = save_dir / filename

        fig.savefig(save_path, dpi=300, bbox_inches='tight')

    if show:
        plt.show()

    # Memória felszabadítás
    plt.close(fig)
