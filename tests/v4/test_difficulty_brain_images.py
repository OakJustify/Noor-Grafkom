import numpy as np
import pygame

from nur_game import config
from nur_game.game.ui import layout


def test_difficulty_cards_show_the_matching_brain_art(game):
    game.state = 'difficulty'
    screen = game.draw()
    assets = config.ROOT / 'cairo/assets/difficulty'
    names = ('normal_brain.png', 'moderate_alzheimer_brain.png', 'severe_alzheimer_brain.png')
    for card, name in zip(layout.difficulty_cards(), names, strict=True):
        image = pygame.image.load(str(assets / name))
        target = image.get_rect(center=(card.centerx, card.y + 73))
        assert card.contains(target)
        alpha = pygame.surfarray.array_alpha(image) == 255
        assert np.count_nonzero(alpha) > 2500
        visible = pygame.surfarray.array3d(screen.subsurface(target))
        assert np.array_equal(visible[alpha], pygame.surfarray.array3d(image)[alpha]), name


def test_difficulty_screen_does_not_explain_the_brain_art(game, monkeypatch):
    labels = []
    render_text = game._ui_text

    def record(text, *args, **kwargs):
        labels.append(text)
        return render_text(text, *args, **kwargs)

    monkeypatch.setattr(game, '_ui_text', record)
    game.state = 'difficulty'
    game.draw()
    assert {'Mudah', 'Sedang', 'Sulit'} <= set(labels)
    spoilers = ('alzheimer', 'otak', 'stadium', 'penyakit', 'diagnosis')
    assert not [text for text in labels if any(word in text.casefold() for word in spoilers)]
