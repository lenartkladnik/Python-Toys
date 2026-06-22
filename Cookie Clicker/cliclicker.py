import keyboard
import time
import math
import os
import sys
import threading
import printover

#Number formatting
def format_int(number: int) -> str:
    f = ""
    if abs(number) < 10**3:
        f = str(number)
        return f.rstrip('0').rstrip('.') if '.' in f else f
    
    if abs(number) < 10**6:
        f = '{0:.3f}'.format(number / 10**3)
        f = f.rstrip('0').rstrip('.') if '.' in f else f
        return f"{f} K"
    
    if abs(number) < 10**9:
        f = '{0:.3f}'.format(number / 10**6)
        f = f.rstrip('0').rstrip('.') if '.' in f else f
        return f"{f} M"
    
    if abs(number) < 10**12:
        f = '{0:.3f}'.format(number / 10**9)
        f = f.rstrip('0').rstrip('.') if '.' in f else f
        return f"{f} B"
    
    if abs(number) < 10**15:
        f = '{0:.3f}'.format(number / 10**12)
        f = f.rstrip('0').rstrip('.') if '.' in f else f
        return f"{f} T"
    
    return f"{number:,}"

def format_int_word(number: int) -> str:
    return format_int(number).replace("K", "thousand").replace("M", "million").replace("B", "billion").replace("T", "trillion")

#Cookie clicker functionality
class CookieClicker:
    def __init__(self) -> None:
        os.system("cls")
        self.structs = ["cursor", "grandma", "farm", "mine", "factory", "bank", "temple"]
        self.amount: dict = [0 for i in range(len(self.structs))]
        self.incr: dict = [0.1, 0.8, 8, 47, 260, 1400, 7800]
        self.cost: dict = [15, 100, 500, 3000, 10000, 1400000, 20000000]
        self.sel = 0
        self.count:int = 0
        self.per_sec: float = 0
        self.file = "cliclicker.save"
        self.cookie = r"""    * -### ###- *
  */@    .    O @\*
 */.   O    .     \*
*|#             * #|*
*|#  *     *   O  #|*
*|#    O  .       #|*
 *\  .   O       ./*
  *\@        O  @/*
    * -### ###- *"""
        
        try:
            self.load()
        except Exception as e:
            self.modifiedError()
        
        threading.Thread(target=self.tick).start()

    def modifiedError(self, *msg: str) -> None:
        os.system("cls")
        print("You are not allowed to modify the save file.")
        os.remove(self.file)
        print("The save file has been deleted. Rerun the program and press S to create a new one.")
        for i in msg: print(i)
        sys.exit()

    def save(self) -> None:
        if not os.path.exists(self.file):
            with open(self.file, "x") as f:
                pass

        with open(self.file, "w+") as f:
            checksum = 0
            for i in ["amount", "cost", "count", "per_sec"]:
                val = eval(f"self.{i}")
                f.write(f"{i}={val}\n")
                checksum += round((sum(val) if isinstance(val, list) else val * sum(map(ord, self.file)) + sum(val) if isinstance(val, list) else val + 1))

            f.write(f"checksum={checksum}")

    def load(self) -> None:
        if os.path.exists(self.file):
            checksum = 0
            evals = []
            with open(self.file, "r") as f:
                for i in f.read().split("\n"):
                    try:
                        var = i.split("=")[0]
                        val = eval(f"{i.split("=")[1]}")
                    except Exception as e:
                        self.modifiedError()

                    if not var == "checksum":
                        checksum += round((sum(val) if isinstance(val, list) else val * sum(map(ord, self.file)) + sum(val) if isinstance(val, list) else val + 1))
                        evals.append([f"self.{var}", val])

                    else:
                        checksum_val = val

            if checksum_val == checksum:
                for i in evals:
                    exec(f"{i[0]}={i[1]}")
                    
            else:
                self.modifiedError()
  
    def display(self) -> str:
        per_sec: float = self.per_sec
        count: int = self.count
        width = 23
        display = f"""{f"{f"{"".join(format_int(count).split(" ")[:-1]).center(width)}\n{f"{format_int_word(count).split(" ")[-1]} cookies".center(width)}" if len(f"{format_int_word(count)} cookies") >= width else f"{format_int_word(count)} cookies".center(width)}"}
{f"per second: {per_sec:,}".center(width)}
{"─" * width}

{self.cookie}
{"\n" * len(self.structs)}
\033[1mHints:\033[0m
• Press S to save.
• Press any key that isn't specified as doing some other function.
• Use the ↑ and ↓ keys to navigate and ENTER to buy the selected item."""

        return display
    
    def shop(self) -> str:
        width = 43
        gen = lambda item, amount, cost, incr, bold: f"""{"┏" if bold else "┌"}{"━" * width if bold else "─" * width}{"┓" if bold else "┐"}
{"┃" if bold else "│"}{f"{f"{f"{item} {amount:,}".ljust(round(width / 2) - len(f"Cps: {incr}"))}Cps: {incr}".ljust(width - len(f"(Cost: {format_int(cost)}) "))}(Cost: {format_int(cost)}) "}{"┃" if bold else "│"}
{"┗" if bold else "└"}{"━" * width if bold else "─" * width}{"┛" if bold else "┘"}"""
              
        shop = ""
        
        for c, i in enumerate(self.structs):
            shop += f"{gen(f"{i[0].upper()}{i[1:]}", self.amount[c], self.cost[c], self.incr[c], True if self.sel == c else False)}\n"

        return shop
    
    def click(self) -> None:
        self.count += 1

    def next_sel(self, direction: str) -> str:
        if direction == "up":
            if self.sel == 0:
                self.sel = len(self.structs) - 1

            else:
                self.sel -= 1

        if direction == "down":
            if self.sel == len(self.structs) - 1:
                self.sel = 0

            else:
                self.sel += 1
                
            
        return self.sel

    def buy(self, index: str) -> None:
        if self.count >= self.cost[index]:
            self.count -= self.cost[index]
            self.per_sec += self.incr[index]
            self.cost[index] = math.ceil(self.cost[index] * 1.15)
            self.amount[index] += 1
            
            time.sleep(0.1)

    @staticmethod
    def comb(display: str, shop: str, width: int = 30) -> str:
        comb = ""
        for c, i in enumerate(display.split("\n")):
            if c >= len(shop.split("\n")):
                comb += f"{i}\n"

            else: 
                comb += f"{i.ljust(width)}{shop.split("\n")[c]}\n"

        return comb
        
    def tick(self) -> None:
        while True:
            if stop.is_set():
                break

            self.per_sec = float('{0:.2f}'.format(self.per_sec))
            if self.per_sec:
                self.count += self.per_sec / 10
                self.count = float('{0:.3f}'.format(self.count))
                   
            printover.pprint(self.comb(self.display(), self.shop()))

            time.sleep(0.1)

def main() -> None:
    clicker = CookieClicker()
    sel = 0
    while True:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            if keyboard.is_pressed("DOWN ARROW"):
                sel = clicker.next_sel("down")

            elif keyboard.is_pressed("UP ARROW"):
                sel = clicker.next_sel("up")
                
            elif keyboard.is_pressed("ENTER"):
                clicker.buy(sel)

            elif keyboard.is_pressed("s"):
                clicker.save()

            else:
                clicker.click()
                while event.event_type == keyboard.KEY_DOWN: event = keyboard.read_event()

if __name__ == "__main__":
    try:

        stop = threading.Event()
        main()
    except KeyboardInterrupt:
        pass