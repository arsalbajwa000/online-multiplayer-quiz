"""
QUIZ SERVER (Kahoot-style) - Python, sockets + threads.

Kaise kaam karta hai:
  - Server ek hi process hai. Har player ke liye ALAG THREAD banta hai (parallelism/concurrency).
  - Saare threads ek shared dictionary `players` aur `answers` use karte hain,
    isliye har jagah `lock` lagaya hai taake race condition na ho.
  - Main thread quiz chalata hai: sawal bhejta hai, wait karta hai, score nikalta hai.
"""
import socket
import threading
import time

HOST = "0.0.0.0"      # 0.0.0.0 = network ke saare devices connect kar sakte hain
PORT = 5000
TIME_LIMIT = 15       # har sawal ke liye seconds

# (sawal, [4 options], sahi option ka number 1-4)
QUESTIONS = [
    ("Which model has one master dividing work among workers?",
     ["Peer-to-peer", "Master-worker", "Pipeline", "Ring"], 2),
    ("Amdahl's Law limits speedup because of the...",
     ["Network latency", "Cache size", "Serial fraction", "Clock speed"], 3),
    ("A race condition happens when...",
     ["Threads finish too fast", "Result depends on timing of shared access",
      "CPU overheats", "Memory is full"], 2),
    ("Which tool stops two threads from entering a critical section together?",
     ["Mutex / Lock", "Compiler", "Router", "Cache"], 1),
    ("Which of these is a distributed system?",
     ["Single laptop", "Cluster of networked nodes", "One CPU core", "USB drive"], 2),
]

# ---------- SHARED DATA (saare threads isko use karte hain) ----------
players = {}                      # name -> {"conn": socket, "score": int}
answers = {}                      # name -> (choice, kitni der mein jawab diya)
lock = threading.Lock()           # shared data ki hifazat (mutual exclusion)
all_answered = threading.Event()  # jab sab jawab de dein to ye set ho jata hai
game_started = False
round_open = False
round_start = 0.0


def send(conn, text):
    """Ek player ko message bhejo."""
    try:
        conn.sendall((text + "\n").encode())
    except OSError:
        pass


def broadcast(text):
    """Saare players ko message bhejo."""
    with lock:
        conns = [p["conn"] for p in players.values()]
    for c in conns:
        send(c, text)


def record_answer(name, choice, conn):
    """Player ka jawab save karo. CRITICAL SECTION: lock ke andar."""
    if choice not in ("1", "2", "3", "4"):
        send(conn, "Type 1, 2, 3 or 4.")
        return
    with lock:
        if not round_open:
            msg, done = "No question is running right now.", False
        elif name in answers:
            msg, done = "You already answered!", False
        else:
            answers[name] = (int(choice), time.time() - round_start)
            msg = "Answer locked in!"
            done = len(answers) == len(players)
    send(conn, msg)
    if done:
        all_answered.set()   # sab ne jawab de diya, wait khatam


def handle_client(conn):
    """Ye function har player ke liye apne thread mein chalta hai."""
    name = None
    f = conn.makefile("r")
    try:
        send(conn, "Welcome! Enter your name:")
        name = f.readline().strip()
        with lock:
            ok = bool(name) and name not in players and not game_started
            if ok:
                players[name] = {"conn": conn, "score": 0}
        if not ok:
            send(conn, "Cannot join (empty/duplicate name or game already started).")
            name = None
            return
        send(conn, f"Hi {name}! Waiting for the host to start...")
        print(f"[+] {name} joined  (total players: {len(players)})")
        for line in f:                       # player ke jawab yahan aate hain
            record_answer(name, line.strip(), conn)
    except (OSError, ValueError):
        pass
    finally:
        if name:
            with lock:
                players.pop(name, None)
            print(f"[-] {name} left")
        conn.close()


def accept_loop(server):
    """Naye players ka intezar karta rehta hai, har ek ke liye naya thread banata hai."""
    while True:
        conn, _ = server.accept()
        threading.Thread(target=handle_client, args=(conn,), daemon=True).start()


def leaderboard():
    with lock:
        board = sorted(players.items(), key=lambda kv: kv[1]["score"], reverse=True)
    lines = ["--- Leaderboard ---"]
    for i, (name, p) in enumerate(board, 1):
        lines.append(f"{i}. {name}: {p['score']}")
    return "\n".join(lines)


def run_game():
    global game_started, round_open, round_start
    with lock:
        game_started = True
    broadcast("\nGame starting! Get ready...")

    for i, (question, options, correct) in enumerate(QUESTIONS, 1):
        with lock:                       # naya round shuru
            answers.clear()
            all_answered.clear()
            round_start = time.time()
            round_open = True
        text = f"\nQuestion {i}/{len(QUESTIONS)}: {question}\n"
        text += "\n".join(f"  {n}) {o}" for n, o in enumerate(options, 1))
        text += f"\nYou have {TIME_LIMIT} seconds. Type 1-4:"
        broadcast(text)
        print(text)

        all_answered.wait(TIME_LIMIT)    # ya to sab jawab dein, ya time khatam

        results = []
        with lock:                       # round band + scoring (barrier point)
            round_open = False
            for name, p in players.items():
                gained = 0
                if name in answers and answers[name][0] == correct:
                    taken = answers[name][1]
                    gained = max(0, int(1000 * (1 - taken / TIME_LIMIT / 2)))
                p["score"] += gained
                results.append((p["conn"], gained))
        for conn, gained in results:
            send(conn, f"Correct answer: {correct}) {options[correct-1]}  |  You got +{gained} points")
        board = leaderboard()
        broadcast(board)
        print(board)
        time.sleep(3)                    # agle sawal se pehle chhota break

    broadcast("\n*** GAME OVER ***")
    broadcast(leaderboard())
    print("\nGame over.")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    threading.Thread(target=accept_loop, args=(server,), daemon=True).start()
    print(f"Server running on port {PORT}. Players can join now.")
    while True:
        input("Press ENTER to start the quiz (when players have joined)...\n")
        if players:
            break
        print("No players yet!")
    run_game()


if __name__ == "__main__":
    main()
