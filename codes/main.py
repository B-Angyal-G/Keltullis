import os
import numpy as np
import copy as c

from dataclasses import dataclass
from pathlib import Path



# GAMES
from games.game_master import game_master
from games.infinite_tictactoe.infinite_tictactoe_game import infinite_tictactoe

# PLAYERS
from players.homo_sapiens_player import homo_sapiens_player
from players.minimax_player import minimax_player
from players.minimax_alphabeta_player import minimax_alphabeta_player
from players.mcts_player import mcts_player
from players.random_player import random_player

# UTILS
from utils.runtime import runtime
from utils.plot_matrix import plot_matrix



@dataclass
class training_data():
    file_name : str
    iteration : int
    param : float


def file2dataclass(file_name : str) -> training_data:
    file_name_parts = file_name.split('-')
    iteration = int( file_name_parts[2][1:] )
    param = float( file_name_parts[3][1:] )

    return training_data(file_name, iteration, param)




if __name__ == "__main__":
    PELDA = 0
    GAME  = 0
    TRAIN = 1
    BATTLE = 1

    if PELDA == 1:
        print("Minimax és Minimax alpha-beta vágás algoritmusok összehasonlítása:")
        player_minimax = minimax_player()
        player_minimax_alphabeta = minimax_alphabeta_player()

        game_string = "4032168020640"
        game = infinite_tictactoe.str2board(game_string)
        


        print('String-ből beolvasott állás:')
        game.print_tokens()
        print()

        move = runtime(player_minimax.get_move, game)[0]
        print('Minimax algoritmus lépése:', move[0])

        print()
        move = runtime(player_minimax_alphabeta.get_move, game)[0]
        print('Minimax alpha-beta vágás algoritmus lépése:', move[0])
        print("\n\n")



    if GAME == 1:
        # Inicializálások
        player_minimax           = minimax_player()
        player_minimax_alphabeta = minimax_alphabeta_player()
        player_homo_sapiens      = homo_sapiens_player()

        game = infinite_tictactoe()
 
        GM = game_master(player_homo_sapiens, player_minimax_alphabeta, game)

        GM.play()



    if TRAIN == 1:
        game = infinite_tictactoe()
        player_mcts = mcts_player()
        

        print('Tanítás:')
        # Első 100 iteráció tanítása 10-es lépésekkel elmentve
        # player_mcts.train(game, 100, 10)
        runtime(player_mcts.train, game, 100, 10)
        print()


        # Tanítás folytatása 1000-es iterációig 100-as lépésekkel
        experience_name = 'mcts-infinite_tictactoe-i100-c1.41'
        player_mcts.set_experience(experience_name)

        runtime(player_mcts.train, game, 900, 9)
        print('\n\n')


    if BATTLE == 1:
        PLAY = 1    # GM-nek

        # === Ábrák mentésének helye === 
        ROOT = Path(__file__).parent
        FIG_FOLDER = ROOT.parent / "data" / "figs"



        # === Adatok beolvasása === 
        DATA_FOLDER = ROOT.parent / "data"

        # MCTS-es file-ok kigyűjtése egy listába
        files = [f.name for f in DATA_FOLDER.iterdir() if f.is_file() and 'bak' not in f.name]

        # Dataclass-á alakítás
        for f in range(len(files)):
            files[f] = file2dataclass(files[f])

        # Rendezés paraméter értéke majd iterációs számok alapján
        files.sort(key=lambda f: (f.param, f.iteration))
        
        # Többdimenziós listává alakítás paraméter értéke szerint -> files_multidim
        i = 0
        files_multidim = []
        files_tmp = []
        while i < len(files):
            p = files[i].param
            while files[i].param == p:
                files_tmp.append(files[i])
                i += 1
                if i == len(files):
                    break
            files_multidim.append(files_tmp)
            files_tmp = []
            

        # Adatok két teszthalmazra bontása:
        battle_sets = []
        tmp_row = []

        for files_with_c in files_multidim:
            for i in range(2):
                for j in range(10):
                    tmp_row.append(files_with_c[i * 9 + j])
                battle_sets.append([])
                battle_sets[-1] = c.deepcopy(tmp_row)
                tmp_row = []



        # === Egymás elleni meccsek lejátszása ===
        game = infinite_tictactoe()
        mcts_player1 = mcts_player(PLAY)
        mcts_player2 = mcts_player(PLAY)

        print('Egymás ellen játszatás:')
        for test_files in battle_sets: 
            matrix_dim = len(test_files)
            result_matrix = np.zeros((matrix_dim, matrix_dim), dtype=float)

            plot_start = test_files[0].iteration
            plot_step = test_files[0].iteration
            print('Teszthalmaz:')
            for f1 in range(len(test_files)):
                experience_name1 = test_files[f1].file_name
                mcts_player1.set_experience(experience_name1)

                for f2 in range(len(test_files)):
                    experience_name2 = test_files[f2].file_name
                    mcts_player2.set_experience(experience_name2)

                    result_summary = [0, 0]
                    max_plays = 100
                    for game_iter in range(max_plays):
                        GM = game_master(mcts_player1, mcts_player2, game)
            
                        result = GM.play()

                        if result == 0.5:
                            result_summary[0] += 0.5
                            result_summary[1] += 0.5
                        else:
                            result_summary[result] += 1

                    result_matrix[f2][f1] = (max_plays - result_summary[0]) / max_plays
                print(f1, test_files[f1].file_name, 'Lejátszva')


            plot_matrix(result_matrix, plot_start, plot_step, test_files[0].param, FIG_FOLDER)
            print('Ábra elmentve')
            print('\n')
