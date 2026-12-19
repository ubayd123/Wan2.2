"""Four aggressive filttr edits. Each line: (label caption, label spoken, value caption, value spoken, pause after, extra)."""
def L(lab, lsp, txt, sp=None, pause=.35, **kw): return dict(label=lab, lsp=lsp, text=txt, sp=sp or txt, pause=pause, **kw)
VIDEOS = {
 'mirror': dict(title='mirror', tint=(14, 18, 24), lines=[
    L(None, None, 'Look at your hands.', pause=.4, acc=[3]),
    L(None, None, 'Twenty times a day, they reach for the same thing.', pause=.45, acc=[0], fx='counter'),
    L(None, None, "You think you're in control?", pause=.3, acc=[4]),
    L(None, None, 'Prove it.', pause=.6, acc=[0, 1], fx='crack'),
    L(None, None, 'Keep the reach.', pause=.25, acc=[2]),
    L(None, None, 'Keep the ritual.', pause=.25, acc=[2]),
    L(None, None, 'Take out the nicotine.', pause=.45, acc=[3]),
    L(None, None, 'Zero smoke. Zero battery.', pause=.35, acc=[1, 3]),
    L(None, None, 'Same hands.', pause=.3, acc=[1]),
    L(None, None, 'Your rules now.', pause=0., acc=[1, 2]),
 ]),
 'countdown': dict(title='countdown', tint=(22, 10, 10), lines=[
    L('10', 'Ten.', 'You know the feeling.', acc=[3]),
    L('9', 'Nine.', 'The pocket check.', acc=[2]),
    L('8', 'Eight.', 'The door.', acc=[1]),
    L('7', 'Seven.', 'The cold.', acc=[1]),
    L('6', 'Six.', 'The lighter.', acc=[1]),
    L('5', 'Five.', 'Five minutes.', acc=[0, 1]),
    L('4', 'Four.', 'Gone.', acc=[0]),
    L('3', 'Three.', 'Every day.', acc=[1]),
    L('2', 'Two.', 'Change one thing.', pause=.5, acc=[1, 2]),
    L('1', 'One.', 'filttr. Zero nicotine.', 'Filter. Zero nicotine.', pause=0., acc=[0, 2]),
 ]),
 'paths': dict(title='two paths', tint=(14, 16, 16), lines=[
    L(None, None, 'Two paths.', pause=.45, acc=[0, 1]),
    L('LEFT', 'Left.', 'Smoke. Stink. Empty wallet.', pause=.5, side='L', acc=[0, 1, 2, 3]),
    L('RIGHT', 'Right.', 'Same break. Same hand. Just a herbal aroma.', pause=.5, side='R', acc=[6, 7]),
    L(None, None, 'Same five minutes.', pause=.25, acc=[1, 2]),
    L(None, None, 'Different ending.', pause=.45, acc=[1]),
    L(None, None, 'Pick a side.', pause=0., acc=[2]),
 ]),
 'rules': dict(title='rules', tint=(14, 18, 12), lines=[
    L('RULE 01', 'Rule one.', 'Nobody touches your break.', acc=[3]),
    L('RULE 02', 'Rule two.', 'The habit stays.', acc=[2]),
    L('RULE 03', 'Rule three.', 'The nicotine goes.', acc=[2]),
    L('RULE 04', 'Rule four.', 'No smoke. No vapour. No battery.', pause=.45, acc=[1, 3, 5]),
    L('RULE 05', 'Rule five.', 'filttr.', 'Filter.', pause=0., acc=[0]),
 ]),
}
