import argparse
from . import pipe, shared
from .io import open_source

def main():
    parser = argparse.ArgumentParser(description='KWIC: UTF-8, stable case-insensitive ordering')
    parser.add_argument('--arch', choices=['pipe','shared'], required=True)
    parser.add_argument('--mode', choices=['file','socket'], default='file')
    parser.add_argument('--in', dest='input')
    parser.add_argument('--out', required=True)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=12345)
    parser.add_argument('--unique', action='store_true', help='Remove duplicate shifts, ignoring case')
    args = parser.parse_args()
    if args.mode == 'file' and not args.input:
        parser.error('--mode file requires --in')
    with open_source(args.mode, args.input, args.host, args.port) as stream:
        with open(args.out, 'w', encoding='utf-8', newline='\n') as sink:
            {'pipe':pipe.run,'shared':shared.run}[args.arch](stream,sink,unique=args.unique)

if __name__ == '__main__':
    main()
