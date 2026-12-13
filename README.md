# Quiz Clone (Python) - PDC Project

## VS Code mein chalane ka tareeqa
1. VS Code mein is folder ko kholo (File > Open Folder > quiz-python).
2. Terminal kholo (Ctrl + `). Pehle terminal mein:   python server.py
3. Terminal panel mein "+" ke saath wale split icon se 2-3 naye terminals kholo.
   Har ek mein:   python client.py     (IP par bas Enter), phir apna naam likho.
4. Server wale terminal mein ENTER dabao -> quiz shuru.
5. Har client terminal mein 1, 2, 3 ya 4 type karke Enter dabao.
(Mac/Linux par `python3` use karna pad sakta hai.)

Dosre laptops/phones se khelna ho to same Wi-Fi par client.py chalao
aur server wale laptop ka IP daalo (Windows: ipconfig, Mac/Linux: ifconfig).

## PDC concepts (viva ke liye)
| Concept | Code mein kahan |
|---|---|
| Multithreading | har player ke liye `handle_client` apne thread mein |
| Shared data | `players` aur `answers` dictionaries |
| Mutual exclusion (Lock) | `with lock:` jahan shared data badalta hai |
| Race condition se bachao | ek player sirf ek baar jawab de sakta hai, round close hone ke baad nahi |
| Synchronization (Event) | `all_answered.wait()` - sab jawab dein ya timeout |
| Client-server distribution | server aur clients alag processes/machines, TCP sockets se baat |
