import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.6))
modes = ['black-box', 'grey-box']
colors = ['#9aa0a6', '#1a73e8']
# left: raw crashes saved (volume)
ax[0].bar(modes, [2415, 115], color=colors)
ax[0].set_title('(a) Raw crashes saved', fontsize=10)
ax[0].set_ylabel('count (avg of 3 runs)')
for i,v in enumerate([2415,115]): ax[0].text(i, v+40, str(v), ha='center', fontsize=9)
# right: distinct ambiguity classes reached (diversity)
ax[1].bar(modes, [4.7, 6.7], color=colors)
ax[1].set_title('(b) Distinct ambiguity classes', fontsize=10)
ax[1].set_ylabel('classes reached (avg of 3 runs)')
ax[1].set_ylim(0, 7.5)
for i,v in enumerate([4.7,6.7]): ax[1].text(i, v+0.1, str(v), ha='center', fontsize=9)
fig.suptitle('Black-box wins on volume; grey-box wins on diversity of bug types', fontsize=10)
fig.tight_layout(rect=[0,0,1,0.93])
fig.savefig('fig_compare.pdf'); fig.savefig('fig_compare.png', dpi=150)
print('figure written')
