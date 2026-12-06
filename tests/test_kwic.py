import io, socket, subprocess, sys, tempfile, unittest
from pathlib import Path
from kwic import pipe, shared
from kwic.io import tokenize

class KWICTest(unittest.TestCase):
    def result(self, module, text):
        output=io.StringIO(); module.run(io.StringIO(text),output); return output.getvalue()
    def test_shift_boundaries(self):
        for module in (pipe,shared):
            self.assertEqual(self.result(module,'\n  \nSolo\na b\n'),'a b\nb a\nSolo\n')
            self.assertEqual(self.result(module,''),'')
    def test_sort_and_stability(self):
        for module in (pipe,shared):
            self.assertEqual(self.result(module,'b\nA\na\nB'),'A\na\nb\nB\n')
    def test_whitespace_unicode(self):
        self.assertEqual(list(tokenize([' a\tb  \n','\n','词　语'])),[('a','b'),('词','语')])
    def test_equivalence(self):
        import random
        random.seed(42)
        text='\n'.join(' '.join(random.choices(['a','A','词','z'],k=random.randrange(7))) for _ in range(100))
        self.assertEqual(self.result(pipe,text),self.result(shared,text))
    def test_socket_and_file_cli(self):
        text='Hello World\nI am  Yoda\nWhy so serious\nFor us so loved the world\n'
        with tempfile.TemporaryDirectory() as folder:
            folder=Path(folder); source=folder/'in.txt'; source.write_text(text,encoding='utf-8')
            reference=None
            for arch in ('pipe','shared'):
                file_out=folder/(arch+'.txt'); net_out=folder/(arch+'net.txt')
                subprocess.run([sys.executable,'-m','kwic','--arch',arch,'--in',str(source),'--out',str(file_out)],check=True)
                process=subprocess.Popen([sys.executable,'-m','kwic','--arch',arch,'--mode','socket','--port','0','--out',str(net_out)],stdout=subprocess.PIPE,text=True)
                try:
                    port=int(process.stdout.readline().split()[1])
                    with socket.create_connection(('127.0.0.1',port),timeout=5) as sock:
                        sock.sendall(text.encode()); sock.shutdown(socket.SHUT_WR)
                    self.assertEqual(process.wait(timeout=10),0)
                finally:
                    if process.poll() is None: process.kill(); process.wait()
                    process.stdout.close()
                self.assertEqual(file_out.read_bytes(),net_out.read_bytes())
                self.assertEqual(len(file_out.read_text().splitlines()),14)
                if reference is None: reference=file_out.read_bytes()
                self.assertEqual(reference,file_out.read_bytes())

if __name__=='__main__': unittest.main()
