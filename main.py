import termcolor as tc
from pyfiglet import Figlet
import itertools
import multiprocessing
import os
from tqdm import tqdm

def worker(start, end, charset, length, part_filename, queue):
	"""Функція для одного процесу"""
	total = end - start
	with open(part_filename, "w") as f:
		for idx, combo in enumerate(itertools.product(charset, repeat=length)):
			if idx < start:
				continue
			if idx >= end:
				break
			password = "".join(combo)
			f.write(password + "\n")

			# оновлення прогресу
			if (idx - start + 1) % 1000 == 0 or idx == end - 1:
				queue.put(min(1000, idx - start + 1))
	queue.put(None)  # кінець роботи

def main():
	length = 8
	charset = "0123456789"
	f = Figlet(font="slant")

	tc.cprint(f.renderText("PASSWORD GENERATOR"), "cyan")

	total = len(charset) ** length
	n_proc = multiprocessing.cpu_count()
	chunk = total // n_proc

	try:
		length = int(input(tc.colored("[*] Enter length of a password: ", "magenta")))
		if length < 1:
			raise ValueError
	except:
		tc.cprint("[-] You entered not a positive number", "red")
		tc.cprint("[-] Using standart length: 8", "red")
		length = 8

	charset = input(tc.colored("[*] Enter charset: ", "magenta"))
	if not charset:
		charset = "0123456789"

	save_to_file_ans = input(tc.colored("[*] Want to save passwords to file(No=n, Yes=y): ", "magenta"))
	save_to_file = save_to_file_ans.lower() == "y"

	if save_to_file:
		filename = input(tc.colored("[*] Enter filename: ", "magenta"))
		open(filename, "w").close()

	total = len(charset) ** length
	generate = input(tc.colored(f"[!] Are you sure you want to generate {total} (No=n, Yes=y): ", "yellow"))
	generate = generate.lower() == "y"

	if generate:
		tc.cprint(f"[*] Generating {total} passwords using {n_proc} processes", "yellow")

		jobs = []
		part_files = []
		queues = []

		for i in range(n_proc):
			start = i * chunk
			end = (i + 1) * chunk if i != n_proc - 1 else total
			part_filename = f"part_{i}.txt"
			part_files.append(part_filename)

			q = multiprocessing.Queue()
			queues.append(q)

			p = multiprocessing.Process(
				target=worker,
				args=(start, end, charset, length, part_filename, q)
			)
			jobs.append(p)
			p.start()

		# прогрес-бар
		with tqdm(total=total, desc="Generating", unit="pwd") as pbar:
			finished = 0
			while finished < n_proc:
				for q in queues:
					while not q.empty():
						msg = q.get()
						if msg is None:
							finished += 1
						else:
							pbar.update(msg)

		for j in jobs:
			j.join()

		# компанування частин у правильному порядку
		with open(filename, "w") as outfile:
			for fname in part_files:
				with open(fname, "r") as infile:
					outfile.write(infile.read())
				os.remove(fname)

		tc.cprint(f"[+] Program ended correctly! Passwords saved in {filename}", "green")
	else:
		tc.cprint(f"[!] User interputed program", "yellow")


if __name__ == "__main__":
	main()
