export default {
  // Navigation
  nav: {
    overview: 'Overview',
    inventory: 'Inventory',
    orders: 'Orders',
    restocking: 'Restocking',
    finance: 'Finance',
    reports: 'Reports',
    backlog: 'Backlog',
    mainNavigation: 'Main navigation',
    collapseSidebar: 'Collapse sidebar',
    expandSidebar: 'Expand sidebar',
    groups: {
      operations: 'Operations',
      analytics: 'Analytics'
    },
    demandForecast: 'Demand Forecast',
    companyName: 'Catalyst Components',
    subtitle: 'Inventory Management System'
  },

  // Dashboard
  dashboard: {
    title: 'Overview',
    kpi: {
      title: 'Key Performance Indicators',
      inventoryTurnover: 'Inventory Turnover Rate',
      ordersFulfilled: 'Orders Fulfilled',
      orderFillRate: 'Order Fill Rate',
      revenue: 'Revenue (Orders)',
      revenueYTD: 'Revenue (Orders) YTD',
      revenueMTD: 'Revenue (Orders) MTD',
      avgProcessingTime: 'Avg Processing Time (Days)',
      goal: 'Goal'
    },
    summary: {
      title: 'Summary'
    },
    orderHealth: {
      title: 'Order Health',
      totalOrders: 'Total Orders',
      revenue: 'Revenue',
      avgOrderValue: 'Avg Order Value',
      onTimeRate: 'On-Time Rate',
      avgFulfillmentDays: 'Avg Fulfillment (Days)',
      total: 'Total'
    },
    ordersByMonth: {
      title: 'Orders by Month'
    },
    inventoryValue: {
      title: 'Inventory Value by Category'
    },
    inventoryShortages: {
      title: 'Inventory Shortages',
      noShortages: 'No inventory shortages - all orders can be fulfilled!',
      noData: 'No inventory data for selected filters',
      orderId: 'Order ID',
      sku: 'SKU',
      itemName: 'Item Name',
      quantityNeeded: 'Quantity Needed',
      quantityAvailable: 'Quantity Available',
      shortage: 'Shortage',
      daysDelayed: 'Days Delayed',
      priority: 'Priority',
      unitsShort: 'units short',
      days: 'days'
    },
    topProducts: {
      title: 'Top Products by Revenue',
      sku: 'SKU',
      product: 'Product',
      category: 'Category',
      warehouse: 'Warehouse',
      stockStatus: 'Stock Status',
      revenue: 'Revenue',
      unitsOrdered: 'Units Ordered',
      firstOrder: 'First Order',
      inStock: 'In Stock',
      lowStock: 'Low Stock'
    }
  },

  // Inventory
  inventory: {
    title: 'Inventory',
    description: 'Track and manage all inventory items',
    stockLevels: 'Stock Levels',
    skus: 'SKUs',
    searchPlaceholder: 'Search by item name...',
    clearSearch: 'Clear search',
    totalItems: 'Total Items',
    totalValue: 'Total Value',
    lowStockItems: 'Low Stock Items',
    warehouses: 'Warehouses',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      name: 'Name',
      category: 'Category',
      warehouse: 'Warehouse',
      quantity: 'Quantity',
      quantityOnHand: 'Quantity on Hand',
      reorderPoint: 'Reorder Point',
      unitCost: 'Unit Cost',
      unitPrice: 'Unit Price',
      totalValue: 'Total Value',
      location: 'Location',
      status: 'Status'
    }
  },

  // Orders
  orders: {
    title: 'Orders',
    description: 'View and manage customer orders',
    allOrders: 'All Orders',
    totalOrders: 'Total Orders',
    totalRevenue: 'Total Revenue',
    avgOrderValue: 'Avg Order Value',
    onTimeDelivery: 'On-Time Delivery',
    itemsCount: '{count} items',
    quantity: 'Qty',
    table: {
      orderNumber: 'Order Number',
      orderId: 'Order ID',
      orderDate: 'Order Date',
      date: 'Date',
      customer: 'Customer',
      category: 'Category',
      warehouse: 'Warehouse',
      items: 'Items',
      value: 'Value',
      totalValue: 'Total Value',
      status: 'Status',
      expectedDelivery: 'Expected Delivery',
      actualDelivery: 'Actual Delivery'
    }
  },

  // Finance/Spending
  finance: {
    title: 'Finance Dashboard',
    description: 'Track revenue, costs, and financial performance',
    totalRevenue: 'Total Revenue',
    totalCosts: 'Total Costs',
    netProfit: 'Net Profit',
    avgOrderValue: 'Avg Order Value',
    fromOrders: 'From {count} orders',
    costBreakdown: 'Procurement + Operational + Labor + Overhead',
    margin: 'margin',
    perOrderRevenue: 'Per order revenue',
    revenueVsCosts: {
      title: 'Monthly Revenue vs Costs',
      revenue: 'Revenue',
      costs: 'Total Costs'
    },
    monthlyCostFlow: {
      title: 'Monthly Cost Flow',
      procurement: 'Procurement',
      operational: 'Operational',
      labor: 'Labor',
      overhead: 'Overhead'
    },
    categorySpending: {
      title: 'Spending by Category',
      ofTotal: 'of total'
    },
    transactions: {
      title: 'Recent Transactions',
      id: 'ID',
      description: 'Description',
      vendor: 'Vendor',
      date: 'Date',
      amount: 'Amount'
    }
  },

  // Demand Forecast
  demand: {
    title: 'Demand Forecast',
    description: 'Analyze demand trends and forecasts',
    increasingDemand: 'Increasing Demand',
    stableDemand: 'Stable Demand',
    decreasingDemand: 'Decreasing Demand',
    itemsCount: '{count} items',
    more: 'more...',
    demandForecasts: 'Demand Forecasts',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      currentDemand: 'Current Demand',
      forecastedDemand: 'Forecasted Demand',
      change: 'Change',
      trend: 'Trend',
      period: 'Period'
    }
  },

  // Filters
  filters: {
    timePeriod: 'Time Period',
    location: 'Location',
    category: 'Category',
    orderStatus: 'Order Status',
    all: 'All',
    allMonths: 'All Months'
  },

  // Restocking
  restocking: {
    title: 'Restocking',
    description: 'Choose a budget and place a restock order for the items with the highest demand gap.',
    budget: 'Budget',
    budgetSlider: 'Restocking budget',
    recommendedTotal: 'Recommended Total',
    remainingBudget: 'Remaining Budget',
    itemsRecommended: 'Items Recommended',
    fullyFunded: '{count} fully funded',
    recommendations: 'Recommendations',
    emptyTitle: 'No items fit this budget',
    emptyDescription: 'Increase the budget to see restocking recommendations.',
    table: {
      sku: 'SKU',
      item: 'Item',
      trend: 'Trend',
      demandGap: 'Demand Gap',
      recommendedQty: 'Recommended Qty',
      unitCost: 'Unit Cost',
      lineTotal: 'Line Total',
      leadTime: 'Lead Time',
      funding: 'Funding'
    },
    funded: {
      full: 'Full',
      partial: 'Partial'
    },
    days: '{count} days',
    placeOrder: 'Place Order',
    placingOrder: 'Placing order...',
    loadError: 'Failed to load recommendations',
    submitError: 'Failed to place order',
    confirmation: {
      title: 'Order submitted',
      message: 'Order {orderNumber} has been submitted. Expected delivery: {date}.',
      viewInOrders: 'View in Orders',
      dismiss: 'Dismiss'
    },
    submittedOrders: {
      title: 'Submitted Orders',
      empty: 'No restocking orders have been submitted yet.',
      loadError: 'Failed to load submitted orders',
      orderNumber: 'Order Number',
      submitted: 'Submitted',
      items: 'Items',
      totalCost: 'Total Cost',
      leadTime: 'Lead Time',
      expectedDelivery: 'Expected Delivery',
      status: 'Status',
      itemsCount: '{count} items'
    }
  },

  // Statuses
  status: {
    submitted: 'Submitted',
    delivered: 'Delivered',
    shipped: 'Shipped',
    processing: 'Processing',
    backordered: 'Backordered',
    inStock: 'In Stock',
    lowStock: 'Low Stock',
    adequate: 'Adequate'
  },

  // Trends
  trends: {
    increasing: 'increasing',
    stable: 'stable',
    decreasing: 'decreasing'
  },

  // Priority
  priority: {
    high: 'High',
    medium: 'Medium',
    low: 'Low'
  },

  // Categories
  categories: {
    circuitBoards: 'Circuit Boards',
    sensors: 'Sensors',
    actuators: 'Actuators',
    controllers: 'Controllers',
    powerSupplies: 'Power Supplies'
  },

  // Spending Categories
  spendingCategories: {
    rawMaterials: 'Raw Materials',
    components: 'Components',
    equipment: 'Equipment',
    consumables: 'Consumables'
  },

  // Warehouses
  warehouses: {
    sanFrancisco: 'San Francisco',
    london: 'London',
    tokyo: 'Tokyo'
  },

  // Months
  months: {
    jan: 'Jan',
    feb: 'Feb',
    mar: 'Mar',
    apr: 'Apr',
    may: 'May',
    jun: 'Jun',
    jul: 'Jul',
    aug: 'Aug',
    sep: 'Sep',
    oct: 'Oct',
    nov: 'Nov',
    dec: 'Dec',
    january: 'January',
    february: 'February',
    march: 'March',
    april: 'April',
    june: 'June',
    july: 'July',
    august: 'August',
    september: 'September',
    october: 'October',
    november: 'November',
    december: 'December'
  },

  // Profile Menu
  profile: {
    profileDetails: 'Profile Details',
    myTasks: 'My Tasks',
    logout: 'Logout'
  },

  // Profile Details Modal
  profileDetails: {
    title: 'Profile Details',
    email: 'Email',
    department: 'Department',
    location: 'Location',
    phone: 'Phone',
    joinDate: 'Join Date',
    employeeId: 'Employee ID',
    close: 'Close'
  },

  // Tasks Modal
  tasks: {
    title: 'My Tasks',
    taskTitle: 'Task Title',
    taskTitlePlaceholder: 'Enter task title...',
    priority: 'Priority',
    dueDate: 'Due Date',
    addTask: 'Add Task',
    noTasks: 'No tasks yet. Add your first task above!',
    deleteTask: 'Delete task',
    deleted: 'Task deleted',
    undo: 'Undo',
    today: 'today',
    tomorrow: 'tomorrow',
    yesterday: 'yesterday',
    daysAgo: '{count} days ago',
    inDays: 'in {count} days',
    statusCompleted: 'Completed',
    statusOverdue: 'Overdue',
    statusDueSoon: 'Due Soon',
    statusUpcoming: 'Upcoming',
    errorAdd: 'Could not add the task. Please try again.',
    errorToggle: 'Could not update the task. Please try again.',
    errorDelete: 'Could not delete the task. Please try again.'
  },

  // Purchase Orders
  purchaseOrder: {
    createPO: 'Create PO',
    viewPO: 'View PO',
    createTitle: 'Create Purchase Order',
    viewTitle: 'Purchase Order Details',
    sku: 'SKU',
    shortage: 'Shortage',
    units: 'units',
    poNumber: 'PO Number',
    status: 'Status',
    supplier: 'Supplier Name',
    supplierPlaceholder: 'Enter supplier name...',
    quantity: 'Quantity',
    unitCost: 'Unit Cost',
    total: 'Total',
    expectedDelivery: 'Expected Delivery Date',
    createdDate: 'Created Date',
    notes: 'Notes',
    noNotes: 'No notes',
    optional: 'optional',
    submit: 'Create Purchase Order',
    submitting: 'Creating...',
    close: 'Close',
    loading: 'Loading purchase order...',
    loadFailed: 'Failed to load purchase order',
    na: 'N/A',
    errors: {
      supplierRequired: 'Supplier name is required',
      quantityInvalid: 'Quantity must be a whole number greater than 0',
      unitCostInvalid: 'Unit cost must be 0 or greater',
      dateRequired: 'Expected delivery date is required',
      datePast: 'Expected delivery date cannot be in the past',
      submitFailed: 'Failed to create purchase order'
    }
  },

  // Language
  language: {
    english: 'English',
    japanese: 'Japanese',
    selectLanguage: 'Select Language'
  },

  // Detail modals
  detailModals: {
    na: 'N/A',
    sku: 'SKU',
    units: '{count} units',
    days: '{count} days',
    category: 'Category',
    warehouse: 'Warehouse',
    status: 'Status',
    backlog: {
      title: 'Inventory Shortage Details',
      priority: '{priority} Priority',
      shortageAmount: 'Shortage Amount',
      daysDelayed: 'Days Delayed',
      orderId: 'Order ID',
      itemSku: 'Item SKU',
      quantityNeeded: 'Quantity Needed',
      quantityAvailable: 'Quantity Available',
      expectedDate: 'Expected Date',
      backordered: 'Backordered'
    },
    inventory: {
      title: 'Inventory Item Details',
      quantityOnHand: 'Quantity on Hand',
      stockLevel: 'Stock Level',
      vsReorder: 'vs. reorder point',
      location: 'Location',
      reorderPoint: 'Reorder Point',
      unitsRemaining: 'Units Remaining',
      unitCost: 'Unit Cost',
      totalValue: 'Total Value'
    },
    product: {
      title: 'Product Details',
      unitsOrdered: 'Units Ordered',
      totalRevenue: 'Total Revenue',
      currentStock: 'Current Stock',
      reorderPoint: 'Reorder Point',
      firstOrderDate: 'First Order Date',
      stockStatus: 'Stock Status',
      outOfStock: 'Out of Stock'
    },
    cost: {
      title: '{month} Cost Breakdown',
      totalCosts: 'Total Costs',
      procurement: 'Procurement',
      operational: 'Operational',
      labor: 'Labor',
      overhead: 'Overhead',
      ofTotal: '{percent}% of total'
    }
  },

  // Reports
  reports: {
    title: 'Performance Reports',
    subtitle: 'View quarterly performance metrics and monthly trends',
    loadError: 'Failed to load reports. Please try again.',
    empty: 'No orders match the selected filters.',
    quarterly: {
      title: 'Quarterly Performance',
      quarter: 'Quarter',
      totalOrders: 'Total Orders',
      totalRevenue: 'Total Revenue',
      avgOrderValue: 'Avg Order Value',
      fulfillmentRate: 'Fulfillment Rate'
    },
    trend: {
      title: 'Monthly Revenue Trend',
      chartLabel: 'Bar chart of monthly revenue: {summary}'
    },
    mom: {
      title: 'Month-over-Month Analysis',
      month: 'Month',
      orders: 'Orders',
      revenue: 'Revenue',
      change: 'Change',
      growthRate: 'Growth Rate'
    },
    stats: {
      totalRevenue: 'Total Revenue (selected period)',
      avgMonthlyRevenue: 'Avg Monthly Revenue',
      totalOrders: 'Total Orders (selected period)',
      bestQuarter: 'Best Performing Quarter'
    }
  },

  // Errors
  errors: {
    loadFailed: "Couldn't load data. Check your connection and try again.",
    retry: 'Retry'
  },

  // View-specific strings
  views: {
    dashboard: {
      actions: 'Actions',
      backlogFiltersNote: "Filters don't apply to backlog items"
    },
    spending: {
      transactionDetails: 'Transaction Details'
    },
    backlog: {
      title: 'Backlog Management',
      description: 'Track and resolve inventory shortages',
      highPriority: 'High Priority',
      mediumPriority: 'Medium Priority',
      lowPriority: 'Low Priority',
      totalItems: 'Total Backlog Items',
      items: 'Backlog Items',
      empty: 'No backlog items - all orders can be fulfilled!',
      orderId: 'Order ID',
      sku: 'SKU',
      itemName: 'Item Name',
      quantityNeeded: 'Quantity Needed',
      quantityAvailable: 'Quantity Available',
      shortage: 'Shortage',
      daysDelayed: 'Days Delayed',
      priority: 'Priority',
      unitsShort: 'units short',
      days: 'days',
      critical: 'Critical',
      filtersNote: "Filters don't apply to backlog items"
    }
  },

  // Common
  common: {
    loading: 'Loading...',
    error: 'Error',
    noData: 'No data available',
    viewDetails: 'View Details',
    close: 'Close',
    save: 'Save',
    cancel: 'Cancel',
    search: 'Search',
    filter: 'Filter',
    export: 'Export',
    items: 'items'
  }
}
