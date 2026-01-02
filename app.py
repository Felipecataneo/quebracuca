import streamlit as st
import heapq
import random
import time
from typing import Tuple, List, Optional, Dict

GOAL = (
    1, 2, 3, 4,
    5, 6, 7, 8,
    9, 10, 11, 12,
    13, 14, 15, 0
)

MOVES = {
    'UP': -4,
    'DOWN': 4,
    'LEFT': -1,
    'RIGHT': 1
}

class Puzzle15:
    def __init__(self, state: List[int]):
        self.state = tuple(state)

    @staticmethod
    def is_solvable(state: Tuple[int]) -> bool:
        inv = 0
        arr = [x for x in state if x != 0]
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                if arr[i] > arr[j]:
                    inv += 1

        zero_row = state.index(0) // 4
        row_from_bottom = 3 - zero_row
        return (inv + row_from_bottom) % 2 == 0

    @staticmethod
    def fix_parity(state: Tuple[int]) -> Tuple[Tuple[int], Optional[Tuple[int, int]]]:
        if Puzzle15.is_solvable(state):
            return state, None

        lst = list(state)
        idxs = [i for i, v in enumerate(lst) if v != 0]

        i, j = idxs[0], idxs[1]
        lst[i], lst[j] = lst[j], lst[i]

        return tuple(lst), (state[i], state[j])

    @staticmethod
    def manhattan(state: Tuple[int]) -> int:
        dist = 0
        for i, v in enumerate(state):
            if v == 0:
                continue
            target = v - 1
            r1, c1 = divmod(i, 4)
            r2, c2 = divmod(target, 4)
            dist += abs(r1 - r2) + abs(c1 - c2)
        return dist

    @staticmethod
    def neighbors(state: Tuple[int]):
        z = state.index(0)
        r, c = divmod(z, 4)

        for move, delta in MOVES.items():
            nz = z + delta
            if (
                (move == 'UP' and r == 0) or
                (move == 'DOWN' and r == 3) or
                (move == 'LEFT' and c == 0) or
                (move == 'RIGHT' and c == 3)
            ):
                continue

            lst = list(state)
            lst[z], lst[nz] = lst[nz], lst[z]
            yield tuple(lst), move

    def solve(self) -> Tuple[Optional[List[str]], Optional[Tuple[int, int]]]:
        start, correction = Puzzle15.fix_parity(self.state)

        pq = []
        heapq.heappush(pq, (Puzzle15.manhattan(start), 0, start))

        came_from: Dict[Tuple, Tuple] = {}
        move_from: Dict[Tuple, str] = {}
        g_score = {start: 0}

        while pq:
            _, g, current = heapq.heappop(pq)

            if current == GOAL:
                path = []
                while current in came_from:
                    path.append(move_from[current])
                    current = came_from[current]
                return path[::-1], correction

            for nxt, move in Puzzle15.neighbors(current):
                new_g = g + 1
                if nxt not in g_score or new_g < g_score[nxt]:
                    g_score[nxt] = new_g
                    f = new_g + Puzzle15.manhattan(nxt)
                    heapq.heappush(pq, (f, new_g, nxt))
                    came_from[nxt] = current
                    move_from[nxt] = move

        return None, correction

    @staticmethod
    def generate(shuffle_moves: int = 100) -> Tuple[int]:
        state = list(GOAL)
        zero = state.index(0)

        for _ in range(shuffle_moves):
            r, c = divmod(zero, 4)
            moves = []
            if r > 0: moves.append(-4)
            if r < 3: moves.append(4)
            if c > 0: moves.append(-1)
            if c < 3: moves.append(1)

            delta = random.choice(moves)
            nz = zero + delta
            state[zero], state[nz] = state[nz], state[zero]
            zero = nz

        return tuple(state)

    @staticmethod
    def apply_move(state: Tuple[int], move: str) -> Tuple[int]:
        z = state.index(0)
        nz = z + MOVES[move]
        lst = list(state)
        lst[z], lst[nz] = lst[nz], lst[z]
        return tuple(lst)


def render_puzzle(state: Tuple[int], key_suffix: str = ""):
    """Renderiza o puzzle com CSS customizado"""
    
    st.markdown("""
    <style>
    .puzzle-container {
        display: inline-block;
        background: #2d5016;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .puzzle-grid {
        display: grid;
        grid-template-columns: repeat(4, 70px);
        grid-template-rows: repeat(4, 70px);
        gap: 8px;
        background: #2d5016;
    }
    .puzzle-tile {
        background: #f0f0f0;
        border: 2px solid #333;
        border-radius: 5px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 28px;
        font-weight: bold;
        color: #000;
        box-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    .puzzle-empty {
        background: #3d6820;
        border: 2px dashed #555;
    }
    </style>
    """, unsafe_allow_html=True)
    
    html = '<div class="puzzle-container"><div class="puzzle-grid">'
    for val in state:
        if val == 0:
            html += '<div class="puzzle-tile puzzle-empty"></div>'
        else:
            html += f'<div class="puzzle-tile">{val}</div>'
    html += '</div></div>'
    
    st.markdown(html, unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="15-Puzzle Solver", layout="centered")
    
    st.title("🎮 15-Puzzle Solver")
    st.markdown("Configure o puzzle e veja a solução sendo executada")
    
    # Inicializa estado
    if 'puzzle_state' not in st.session_state:
        st.session_state.puzzle_state = list(GOAL)
    
    if 'solving' not in st.session_state:
        st.session_state.solving = False
    
    if 'solution_steps' not in st.session_state:
        st.session_state.solution_steps = []
    
    if 'current_step' not in st.session_state:
        st.session_state.current_step = 0
    
    if 'correction_made' not in st.session_state:
        st.session_state.correction_made = None
    
    # Controles
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎲 Embaralhar", use_container_width=True):
            st.session_state.puzzle_state = list(Puzzle15.generate(shuffle_moves=50))
            st.session_state.solving = False
            st.session_state.solution_steps = []
            st.session_state.current_step = 0
            st.session_state.correction_made = None
            st.rerun()
    
    with col2:
        if st.button("♻️ Resetar", use_container_width=True):
            st.session_state.puzzle_state = list(GOAL)
            st.session_state.solving = False
            st.session_state.solution_steps = []
            st.session_state.current_step = 0
            st.session_state.correction_made = None
            st.rerun()
    
    with col3:
        if st.button("✨ Resolver", use_container_width=True, type="primary"):
            puzzle = Puzzle15(st.session_state.puzzle_state)
            
            with st.spinner("Calculando solução..."):
                solution, correction = puzzle.solve()
                if solution:
                    st.session_state.solution_steps = solution
                    st.session_state.current_step = 0
                    st.session_state.solving = True
                    st.session_state.correction_made = correction
                    
                    if correction:
                        st.info(f"ℹ️ Configuração impossível detectada. Trocadas automaticamente: {correction[0]} ↔ {correction[1]}")
                    
                    st.rerun()
                else:
                    st.error("Nenhuma solução encontrada")
    
    st.markdown("---")
    
    # Editor manual
    with st.expander("✏️ Editor Manual"):
        st.markdown("**Configure manualmente (0 = espaço vazio):**")
        
        new_state = []
        for row in range(4):
            cols = st.columns(4)
            for col in range(4):
                idx = row * 4 + col
                val = cols[col].number_input(
                    f"[{row},{col}]",
                    min_value=0,
                    max_value=15,
                    value=st.session_state.puzzle_state[idx],
                    key=f"input_{idx}",
                    label_visibility="collapsed"
                )
                new_state.append(val)
        
        if st.button("Aplicar Configuração"):
            # Validação
            if sorted(new_state) != list(range(16)):
                st.error("❌ Deve conter todos os números de 0 a 15 exatamente uma vez")
            else:
                st.session_state.puzzle_state = new_state
                st.session_state.solving = False
                st.session_state.solution_steps = []
                st.session_state.current_step = 0
                st.session_state.correction_made = None
                st.success("✅ Configuração aplicada!")
                st.rerun()
    
    st.markdown("---")
    
    # Display do puzzle
    current_display_state = tuple(st.session_state.puzzle_state)
    
    if st.session_state.solving and st.session_state.solution_steps:
        # Aplica correção se houver
        if st.session_state.correction_made:
            corrected_state, _ = Puzzle15.fix_parity(current_display_state)
            current_display_state = corrected_state
        
        # Aplicar movimentos até o passo atual
        for i in range(st.session_state.current_step):
            current_display_state = Puzzle15.apply_move(current_display_state, st.session_state.solution_steps[i])
    
    st.markdown("### Estado Atual")
    render_puzzle(current_display_state)
    
    # Controles de animação
    if st.session_state.solving and st.session_state.solution_steps:
        st.markdown("---")
        st.markdown(f"### 🎬 Reproduzindo Solução")
        st.markdown(f"**Passo {st.session_state.current_step}/{len(st.session_state.solution_steps)}**")
        
        if st.session_state.current_step < len(st.session_state.solution_steps):
            st.info(f"**Próximo movimento:** {st.session_state.solution_steps[st.session_state.current_step]}")
        else:
            st.success("✅ Puzzle resolvido!")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("⏮️ Início", use_container_width=True):
                st.session_state.current_step = 0
                st.rerun()
        
        with col2:
            if st.button("◀️ Anterior", use_container_width=True):
                if st.session_state.current_step > 0:
                    st.session_state.current_step -= 1
                    st.rerun()
        
        with col3:
            if st.button("▶️ Próximo", use_container_width=True):
                if st.session_state.current_step < len(st.session_state.solution_steps):
                    st.session_state.current_step += 1
                    st.rerun()
        
        with col4:
            if st.button("⏭️ Fim", use_container_width=True):
                st.session_state.current_step = len(st.session_state.solution_steps)
                st.rerun()
        
        # Auto-play
        speed = st.slider("Velocidade (ms)", 100, 2000, 500, 100)
        
        col_play, col_stop = st.columns(2)
        with col_play:
            auto_play = st.button("▶️ Auto-Play", use_container_width=True)
        with col_stop:
            if st.button("⏹️ Parar", use_container_width=True):
                st.session_state.solving = False
                st.rerun()
        
        if auto_play:
            placeholder = st.empty()
            while st.session_state.current_step < len(st.session_state.solution_steps):
                st.session_state.current_step += 1
                time.sleep(speed / 1000)
                st.rerun()
        
        # Lista de movimentos
        with st.expander("📋 Ver Todos os Movimentos"):
            for i, move in enumerate(st.session_state.solution_steps):
                prefix = "➡️" if i == st.session_state.current_step else "✓" if i < st.session_state.current_step else "⬜"
                st.markdown(f"{prefix} **{i+1}.** {move}")
    
    # Info
    st.markdown("---")
    is_solved = tuple(st.session_state.puzzle_state) == GOAL
    is_solvable = Puzzle15.is_solvable(tuple(st.session_state.puzzle_state))
    manhattan = Puzzle15.manhattan(tuple(st.session_state.puzzle_state))
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Status", "✅ Resolvido" if is_solved else "❌ Não resolvido")
    col2.metric("Paridade", "✅ Válida" if is_solvable else "⚠️ Corrigida")
    col3.metric("Distância Manhattan", manhattan)


if __name__ == "__main__":
    main()

