"""Update signed feature votes from a stable vector of hash bits."""


def update_votes(votes, mask, weight):
    for index, count in enumerate(votes):
        votes[index] = count + (weight if mask & (1 << index) else -weight)


def signature(votes):
    return sum(1 << index for index, value in enumerate(votes) if value > 0)
