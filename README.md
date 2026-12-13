Quiz Clone (Python) - PDC Project
How to run in VS Code
Open this folder in VS Code (File > Open Folder > quiz-python).
Open the terminal (Ctrl + ). In the first terminal, run: python server.py`
Use the split icon next to the "+" in the terminal panel to open 2-3 new terminals. In each one, run: python client.py (just press Enter at the IP prompt), then type your name.
Press ENTER in the server terminal to start the quiz.
In each client terminal, type 1, 2, 3 or 4 and press Enter to answer.

(On Mac/Linux you may need to use python3 instead of python.)

To play from other laptops or phones, run client.py on the same Wi-Fi network and enter the IP address of the laptop running the server (Windows: ipconfig, Mac/Linux: ifconfig).

PDC concepts (for the viva)
Concept	Where it appears in the code
Multithreading	handle_client runs in its own thread for every player
Shared data	The players and answers dictionaries
Mutual exclusion (Lock)	with lock: wherever shared data is modified
Race condition prevention	A player can answer only once, and not after the round has closed
Synchronization (Event)	all_answered.wait() - waits until everyone answers or the timeout expires
Client-server distribution	Server and clients are separate processes/machines communicating over TCP sockets
