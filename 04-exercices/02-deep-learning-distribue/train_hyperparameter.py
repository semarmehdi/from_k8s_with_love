import os
import tempfile
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision.datasets import CIFAR10
from torchvision.transforms import ToTensor, Normalize, Compose

from ray import train, tune
from ray.tune.search.optuna import OptunaSearch

# ---- Config dataset (PVC partagé conseillé) ----
DATA_DIR = os.environ.get("DATA_DIR", "/datasets/cifar10")  # sinon fallback tmp
if not os.path.exists(DATA_DIR):
    DATA_DIR = os.path.join(tempfile.gettempdir(), "cifar10")


# ---- CNN simple pour CIFAR10 (3 canaux) ----
class CNN(nn.Module):
    def __init__(self, units: int):
        super().__init__()
        self.conv1 = nn.Conv2d(3, units, kernel_size=3, stride=1, padding=1)
        self.conv2 = nn.Conv2d(units, units * 2, kernel_size=3, stride=1, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.dropout = nn.Dropout(0.25)
        # Après 2 pools sur 32x32 -> 8x8
        self.fc1 = nn.Linear(units * 2 * 8 * 8, 128)
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))  # 32->16
        x = self.pool(F.relu(self.conv2(x)))  # 16->8
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        return self.fc2(x)


def build_loaders(batch_size: int):
    transform = Compose(
        [
            ToTensor(),
            Normalize(mean=(0.4914, 0.4822, 0.4465), std=(0.2470, 0.2435, 0.2616)),
        ]
    )
    train_set = CIFAR10(
        root=DATA_DIR,
        train=True,
        download=not os.path.exists(os.path.join(DATA_DIR, "cifar-10-batches-py")),
        transform=transform,
    )
    test_set = CIFAR10(root=DATA_DIR, train=False, download=False, transform=transform)
    train_loader = DataLoader(
        train_set, batch_size=batch_size, shuffle=True, num_workers=2
    )
    test_loader = DataLoader(
        test_set, batch_size=batch_size, shuffle=False, num_workers=2
    )
    return train_loader, test_loader


def objective(config):
    # Hyperparams depuis Ray Tune
    units = config["units"]
    lr = config.get("lr", 1e-3)
    batch_size = config.get("batch_size", 128)
    epochs = config.get("epochs_per_iter", 1)  # 1 epoch = 1 iteration
    max_iters = config.get("training_iteration", 5)  # nb d'iterations

    device = "cpu"  # GPU: "cuda" si dispo
    model = CNN(units).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    train_loader, test_loader = build_loaders(batch_size)

    for it in range(max_iters):
        # ---- Train (1 epoch) ----
        model.train()
        running = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            running += loss.item()
        avg_loss = running / max(1, len(train_loader))

        # ---- Eval ----
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in test_loader:
                images, labels = images.to(device), labels.to(device)
                preds = model(images).argmax(dim=1)
                total += labels.size(0)
                correct += (preds == labels).sum().item()
        acc = correct / total

        # Report à Ray Tune (1 report = 1 training_iteration)
        train.report(
            {"training_iteration": it + 1, "mean_accuracy": acc, "loss": avg_loss}
        )


# ---- Espace de recherche & Tuner ----
search_space = {
    "units": tune.randint(16, 128),  # taille des canaux
    "lr": tune.loguniform(1e-4, 3e-3),
    "batch_size": tune.choice([64, 128]),
    "epochs_per_iter": 1,
    "training_iteration": 5,  # total ~5 epochs / essai
}
algo = OptunaSearch()

tuner = tune.Tuner(
    tune.with_resources(
        objective, resources={"cpu": 2}
    ),  # ajuste si tu veux paralléliser
    tune_config=tune.TuneConfig(
        metric="mean_accuracy",
        mode="max",
        search_alg=algo,
        num_samples=6,  # nombre d'essais HPO
    ),
    run_config=train.RunConfig(
        name="cifar10-cnn-optuna",
        stop=None,  # tu peux aussi mettre {"mean_accuracy": 0.60}
    ),
    param_space=search_space,
)

if __name__ == "__main__":
    results = tuner.fit()
    print("Best config is:", results.get_best_result().config)
