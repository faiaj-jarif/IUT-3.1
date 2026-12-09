# Design Patterns Cheat Sheet (Quiz 2 & Lab Exam 1)


## UML Arrow Quick Reference (Quiz 2 Strict Grading)

| Relationship | Meaning | Paper Drawing | Mermaid |
| --- | --- | --- | --- |
| **Inheritance (`extends`)** | Child *is-a* Parent class | Solid line + **hollow triangle** (`──▷`) | `< |
| **Implementation (`implements`)** | Class *implements* Interface | Dashed line + **hollow triangle** (`- -▷`) | `< |
| **Aggregation (`has-a`)** | Class holds a reference to another | Solid line + **hollow diamond** (`◇──▶`) | `o-->` |
| **Composition (`contains`)** | Container owns parts (strong `has-a`) | Solid line + **filled diamond** (`◆──▶`) | `*-->` |
| **Dependency (`uses / creates`)** | Method temporarily uses or creates it | Dashed line + **open arrow** (`- -▶`) | `..>` |

---

## 1. Strategy Pattern *(Behavioral)*

### Explanation

Puts multiple interchangeable ways of doing the same job into separate classes behind one shared interface. The main class (**Context**) holds a reference to that interface so behaviors can be swapped at runtime without `if-else` chains.

* **Parts:** `Strategy` (interface), `ConcreteStrategies` (algorithm classes), `Context` (holds and delegates to the strategy).
* **Spot it when:** One task has multiple interchangeable rules/algorithms that can change at runtime.

### Code (Java)

```java
// 1. Strategy Interface
interface DiscountStrategy {
    double apply(double price);
}

// 2. Concrete Strategies
class RegularPrice implements DiscountStrategy {
    @Override
    public double apply(double price) {
        return price;
    }
}

class SeasonalDiscount implements DiscountStrategy {
    @Override
    public double apply(double price) {
        return price * 0.80; // 20% off
    }
}

class FlatCouponDiscount implements DiscountStrategy {
    private final double amount;

    public FlatCouponDiscount(double amount) {
        this.amount = amount;
    }

    @Override
    public double apply(double price) {
        return Math.max(0, price - amount);
    }
}

// 3. Context
class Order {
    private DiscountStrategy discount;

    public Order(DiscountStrategy discount) {
        this.discount = discount;
    }

    public void setDiscount(DiscountStrategy discount) {
        this.discount = discount;
    }

    public double finalPrice(double basePrice) {
        return discount.apply(basePrice);
    }
}

// 4. Usage
public class Main {
    public static void main(String[] args) {
        Order order = new Order(new SeasonalDiscount());
        System.out.println(order.finalPrice(100)); // 80.0

        order.setDiscount(new FlatCouponDiscount(15));
        System.out.println(order.finalPrice(100)); // 85.0
    }
}

```

### Diagram

* `Order` **`◇──▶`** `DiscountStrategy` *(has-a — swaps strategy at runtime)*
* `RegularPrice`, `SeasonalDiscount`, `FlatCouponDiscount` **`- -▷`** `DiscountStrategy` *(implements)*

```mermaid
classDiagram
    class Order {
        -DiscountStrategy discount
        +setDiscount(DiscountStrategy)
        +finalPrice(double) double
    }
    class DiscountStrategy {
        <<interface>>
        +apply(double) double
    }
    class RegularPrice {
        +apply(double) double
    }
    class SeasonalDiscount {
        +apply(double) double
    }
    class FlatCouponDiscount {
        +apply(double) double
    }

    Order o--> DiscountStrategy : has-a
    DiscountStrategy <|.. RegularPrice : implements
    DiscountStrategy <|.. SeasonalDiscount : implements
    DiscountStrategy <|.. FlatCouponDiscount : implements

```

---

## 2. Template Method Pattern *(Behavioral)*

### Explanation

Locks the fixed step-by-step order of an algorithm inside a `final` method in an abstract base class, while letting subclasses fill in only the varying `abstract` steps. Subclasses cannot skip or reorder the workflow.

* **Parts:** `Abstract Base Class` (contains `final` template method + shared concrete steps + `abstract` varying steps), `Concrete Subclasses` (override only varying steps).
* **Spot it when:** Multiple classes share the exact same multi-step workflow, but a few individual steps differ.

### Code (Java)

```java
// 1. Abstract Base Class
abstract class ReportGenerator {

    // Template Method: 'final' locks the exact order of steps
    public final void generate() {
        String data = fetchData();
        String formatted = formatContent(data);
        saveReport(formatted);
    }

    // Shared concrete steps
    private String fetchData() {
        return "Sales: $5000";
    }

    private void saveReport(String content) {
        System.out.println("Saving -> " + content);
    }

    // Varying step overridden by subclasses
    protected abstract String formatContent(String rawData);
}

// 2. Concrete Subclasses
class PdfReportGenerator extends ReportGenerator {
    @Override
    protected String formatContent(String rawData) {
        return "[PDF Document] " + rawData;
    }
}

class CsvReportGenerator extends ReportGenerator {
    @Override
    protected String formatContent(String rawData) {
        return "metric,value\n" + rawData.replace(": ", ",");
    }
}

// 3. Usage
public class Main {
    public static void main(String[] args) {
        ReportGenerator pdf = new PdfReportGenerator();
        pdf.generate();

        ReportGenerator csv = new CsvReportGenerator();
        csv.generate();
    }
}

```

### Diagram

* `PdfReportGenerator`, `CsvReportGenerator` **`──▷`** `ReportGenerator` *(extends — solid line, no `has-a` arrow)*

```mermaid
classDiagram
    class ReportGenerator {
        <<abstract>>
        +generate() final
        -fetchData()
        -saveReport()
        #formatContent(String)*
    }
    class PdfReportGenerator {
        #formatContent(String)
    }
    class CsvReportGenerator {
        #formatContent(String)
    }

    ReportGenerator <|-- PdfReportGenerator : extends
    ReportGenerator <|-- CsvReportGenerator : extends

```

---

## 3. Simple Factory Pattern *(Creational)*

### Explanation

Moves object creation (`new`) into one dedicated factory class. The client passes an input parameter (e.g., a type string), and the factory decides which concrete class to instantiate and returns it behind a shared interface.

* **Parts:** `Product` (interface), `ConcreteProducts` (created classes), `Factory` (central `create(...)` method), `Client`.
* **Spot it when:** Objects must be instantiated dynamically from input strings, config values, or user choices without exposing `new` to the client.

### Code (Java)

```java
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;

// 1. Product Interface
interface Notification {
    void send(String message);
}

// 2. Concrete Products
class EmailNotification implements Notification {
    @Override
    public void send(String message) {
        System.out.println("Email: " + message);
    }
}

class SmsNotification implements Notification {
    @Override
    public void send(String message) {
        System.out.println("SMS: " + message);
    }
}

// 3. Simple Factory (Map-based to avoid if-else chains)
class NotificationFactory {
    private final Map<String, Supplier<Notification>> creators = new HashMap<>();

    public NotificationFactory() {
        creators.put("email", EmailNotification::new);
        creators.put("sms", SmsNotification::new);
    }

    public Notification create(String channel) {
        Supplier<Notification> creator = creators.get(channel.toLowerCase());
        if (creator == null) {
            throw new IllegalArgumentException("Unknown channel: " + channel);
        }
        return creator.get(); // Returns a fresh instance
    }
}

// 4. Client
class OrderService {
    private final NotificationFactory factory;

    public OrderService(NotificationFactory factory) {
        this.factory = factory;
    }

    public void confirmOrder(String channel) {
        Notification notification = factory.create(channel);
        notification.send("Your order is confirmed!");
    }
}

// 5. Usage
public class Main {
    public static void main(String[] args) {
        OrderService service = new OrderService(new NotificationFactory());
        service.confirmOrder("email");
        service.confirmOrder("sms");
    }
}

```

### Diagram

* `OrderService` **`◇──▶`** `NotificationFactory` *(has-a)*
* `NotificationFactory` **`- -▶`** `Notification` *(creates / returns)*
* `EmailNotification`, `SmsNotification` **`- -▷`** `Notification` *(implements)*

```mermaid
classDiagram
    class OrderService {
        -NotificationFactory factory
        +confirmOrder(String)
    }
    class NotificationFactory {
        +create(String) Notification
    }
    class Notification {
        <<interface>>
        +send(String)
    }
    class EmailNotification {
        +send(String)
    }
    class SmsNotification {
        +send(String)
    }

    OrderService o--> NotificationFactory : has-a
    NotificationFactory ..> Notification : creates
    Notification <|.. EmailNotification : implements
    Notification <|.. SmsNotification : implements

```

---

## 4. Null Object Pattern *(Behavioral — Quiz 2)*

### Explanation

Replaces `null` references with a real "do-nothing" object implementing the exact same interface as the real object. Clients call methods directly without scattering `if (x != null)` checks everywhere.

* **Parts:** `Common Interface`, `Real Object` (does real work), `Null Object` (empty method body or safe neutral default), `Client`.
* **Spot it when:** An optional dependency (logger, discount, guest user, empty handler) might be absent, and you want safe default behavior with zero null checks.

### Code (Java)

```java
// 1. Common Interface
interface Logger {
    void log(String message);
}

// 2. Real Object
class ConsoleLogger implements Logger {
    @Override
    public void log(String message) {
        System.out.println("[LOG] " + message);
    }
}

// 3. Null Object (safe do-nothing implementation)
class NullLogger implements Logger {
    @Override
    public void log(String message) {
        // Intentionally does nothing
    }
}

// 4. Client (no null checks needed)
class PaymentService {
    private final Logger logger;

    public PaymentService(Logger logger) {
        this.logger = logger;
    }

    public void pay(double amount) {
        logger.log("Starting payment of $" + amount);
        logger.log("Payment completed.");
    }
}

// 5. Usage
public class Main {
    public static void main(String[] args) {
        PaymentService loud = new PaymentService(new ConsoleLogger());
        loud.pay(50.0); // Prints logs

        PaymentService silent = new PaymentService(new NullLogger());
        silent.pay(50.0); // Runs safely, prints nothing
    }
}

```

### Diagram

* `PaymentService` **`◇──▶`** `Logger` *(has-a — never directly knows about `NullLogger`)*
* `ConsoleLogger`, `NullLogger` **`- -▷`** `Logger` *(implements)*

```mermaid
classDiagram
    class PaymentService {
        -Logger logger
        +pay(double)
    }
    class Logger {
        <<interface>>
        +log(String)
    }
    class ConsoleLogger {
        +log(String)
    }
    class NullLogger {
        +log(String)
    }

    PaymentService o--> Logger : has-a
    Logger <|.. ConsoleLogger : implements
    Logger <|.. NullLogger : implements

```

---

## 5. Observer Pattern *(Behavioral — Quiz 2)*

### Explanation

Allows one object (**Subject**) to maintain a list of dependent listeners (**Observers**) and automatically notify all of them whenever its state changes. Observers can subscribe or unsubscribe dynamically at runtime.

* **Parts:** `Subject` (`subscribe`, `unsubscribe`, `notifyObservers`), `Observer Interface` (`update`), `Concrete Observers` (individual reactions).
* **Spot it when:** A state change in one object must automatically trigger updates in multiple decoupled objects (alerts, feeds, displays, subscribers).

### Code (Java)

```java
import java.util.ArrayList;
import java.util.List;

// 1. Observer Interface
interface PriceObserver {
    void onPriceChanged(String symbol, double newPrice);
}

// 2. Concrete Observers
class MobileAlert implements PriceObserver {
    @Override
    public void onPriceChanged(String symbol, double newPrice) {
        System.out.println("Mobile Alert: " + symbol + " is now $" + newPrice);
    }
}

class TradingBot implements PriceObserver {
    @Override
    public void onPriceChanged(String symbol, double newPrice) {
        if (newPrice < 100.0) {
            System.out.println("Trading Bot: Buying " + symbol + " at $" + newPrice);
        }
    }
}

// 3. Subject (Publisher)
class StockTicker {
    private final List<PriceObserver> observers = new ArrayList<>();

    public void subscribe(PriceObserver observer) {
        observers.add(observer);
    }

    public void unsubscribe(PriceObserver observer) {
        observers.remove(observer);
    }

    public void updatePrice(String symbol, double newPrice) {
        notifyObservers(symbol, newPrice);
    }

    private void notifyObservers(String symbol, double newPrice) {
        for (PriceObserver observer : observers) {
            observer.onPriceChanged(symbol, newPrice);
        }
    }
}

// 4. Usage
public class Main {
    public static void main(String[] args) {
        StockTicker ticker = new StockTicker();
        PriceObserver alert = new MobileAlert();
        PriceObserver bot = new TradingBot();

        ticker.subscribe(alert);
        ticker.subscribe(bot);
        ticker.updatePrice("ACME", 95.50); // Both notified

        ticker.unsubscribe(bot);
        ticker.updatePrice("ACME", 92.00); // Only MobileAlert notified
    }
}

```

### Diagram

* `StockTicker` **`◇──▶`** `PriceObserver` *(has-a `0..*` list of observers)*
* `MobileAlert`, `TradingBot` **`- -▷`** `PriceObserver` *(implements)*

```mermaid
classDiagram
    class StockTicker {
        -List observers
        +subscribe(PriceObserver)
        +unsubscribe(PriceObserver)
        +updatePrice(String, double)
        -notifyObservers(String, double)
    }
    class PriceObserver {
        <<interface>>
        +onPriceChanged(String, double)
    }
    class MobileAlert {
        +onPriceChanged(String, double)
    }
    class TradingBot {
        +onPriceChanged(String, double)
    }

    StockTicker "1" o--> "0..*" PriceObserver : notifies
    PriceObserver <|.. MobileAlert : implements
    PriceObserver <|.. TradingBot : implements

```

---

## 6. Composite Pattern *(Structural — Quiz 2)*

### Explanation

Treats a single item (**Leaf**) and a container holding multiple items (**Composite**) identically through one shared interface. Containers can hold leaves and other containers, creating a recursive tree hierarchy.

* **Parts:** `Component` (shared interface), `Leaf` (single item), `Composite` (implements `Component` **and** holds a list of `Component`s).
* **Spot it when:** You have nested part-whole trees (folders/files, boxes/products, zones/devices, menus/submenus) where one operation runs uniformly on a single item or a whole group.

### Code (Java)

```java
import java.util.ArrayList;
import java.util.List;

// 1. Component Interface
interface FileSystemItem {
    int getSize();
}

// 2. Leaf (single item)
class FileItem implements FileSystemItem {
    private final String name;
    private final int sizeKB;

    public FileItem(String name, int sizeKB) {
        this.name = name;
        this.sizeKB = sizeKB;
    }

    @Override
    public int getSize() {
        return sizeKB;
    }
}

// 3. Composite (container holding leaves and/or nested composites)
class Folder implements FileSystemItem {
    private final String name;
    private final List<FileSystemItem> children = new ArrayList<>();

    public Folder(String name) {
        this.name = name;
    }

    public void add(FileSystemItem item) {
        children.add(item);
    }

    public void remove(FileSystemItem item) {
        children.remove(item);
    }

    @Override
    public int getSize() {
        int total = 0;
        for (FileSystemItem child : children) {
            total += child.getSize();
        }
        return total;
    }
}

// 4. Usage
public class Main {
    public static void main(String[] args) {
        FileSystemItem notes = new FileItem("notes.txt", 20);
        FileSystemItem photo = new FileItem("photo.jpg", 150);

        Folder subFolder = new Folder("Pictures");
        subFolder.add(photo);

        Folder root = new Folder("Documents");
        root.add(notes);
        root.add(subFolder);

        System.out.println("Single file: " + notes.getSize() + " KB"); // 20 KB
        System.out.println("Whole folder: " + root.getSize() + " KB"); // 170 KB
    }
}

```

### Diagram *(Quiz 2 Arrow Warning!)*

**TWO distinct arrows between `Folder` and `FileSystemItem`)**

* `FileItem`, `Folder` **`- -▷`** `FileSystemItem` *(implements — a Folder **is-a** FileSystemItem)*
* `Folder` **`◆──▶`** `FileSystemItem` *(contains `0..*` — a Folder **has-a** list of FileSystemItems)*

```mermaid
classDiagram
    class FileSystemItem {
        <<interface>>
        +getSize() int
    }
    class FileItem {
        -int sizeKB
        +getSize() int
    }
    class Folder {
        -List children
        +add(FileSystemItem)
        +remove(FileSystemItem)
        +getSize() int
    }

    FileSystemItem <|.. FileItem : implements
    FileSystemItem <|.. Folder : implements
    Folder "1" *--> "0..*" FileSystemItem : contains

```

---

## 7. Chain of Responsibility Pattern *(Behavioral — Quiz 2)*

### Explanation

Passes a request along a sequence of handler objects. Each handler either processes the request or forwards it to the `next` handler in the chain. The sender only calls the first handler and does not know which one will finish the job.

* **Parts:** `Abstract Handler` (holds `next` reference + `setNext()` + `handle()`), `Concrete Handlers` (process or forward), `Client` (chains handlers together).
* **Spot it when:** Requests flow through sequential tiers (approval levels, support escalation, ATM cash dispensers, validation/middleware pipelines).

### Code (Java)

```java
// 1. Abstract Handler
abstract class Approver {
    protected Approver next;

    public Approver setNext(Approver next) {
        this.next = next;
        return next;
    }

    public abstract void approve(double amount);

    protected void forward(double amount) {
        if (next != null) {
            next.approve(amount);
        } else {
            System.out.println("Expense of $" + amount + " rejected.");
        }
    }
}

// 2. Concrete Handlers
class TeamLead extends Approver {
    @Override
    public void approve(double amount) {
        if (amount <= 500) {
            System.out.println("TeamLead approved $" + amount);
        } else {
            forward(amount);
        }
    }
}

class Manager extends Approver {
    @Override
    public void approve(double amount) {
        if (amount <= 2000) {
            System.out.println("Manager approved $" + amount);
        } else {
            forward(amount);
        }
    }
}

class Director extends Approver {
    @Override
    public void approve(double amount) {
        if (amount <= 10000) {
            System.out.println("Director approved $" + amount);
        } else {
            forward(amount);
        }
    }
}

// 3. Usage
public class Main {
    public static void main(String[] args) {
        Approver lead = new TeamLead();
        Approver manager = new Manager();
        Approver director = new Director();

        lead.setNext(manager).setNext(director);

        lead.approve(300);   // TeamLead
        lead.approve(1500);  // Manager
        lead.approve(8000);  // Director
        lead.approve(25000); // Rejected
    }
}

```

### Diagram *(Quiz 2 Arrow Warning!)*

**Inheritance + Self-looping `has-a`**

* `TeamLead`, `Manager`, `Director` **`──▷`** `Approver` *(extends — solid hollow triangle)*
* `Approver` **`◇──▶`** `Approver` *(self-association looping back to itself, labeled `next`)*

```mermaid
classDiagram
    class Approver {
        <<abstract>>
        #Approver next
        +setNext(Approver) Approver
        +approve(double)*
        #forward(double)
    }
    class TeamLead {
        +approve(double)
    }
    class Manager {
        +approve(double)
    }
    class Director {
        +approve(double)
    }

    Approver o--> Approver : next (0..1)
    Approver <|-- TeamLead : extends
    Approver <|-- Manager : extends
    Approver <|-- Director : extends

```