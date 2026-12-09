from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request,'home.html')

#services page
def services(request):
    return render(request,'services.html')


#service details page

def service_detail(request, service_slug):

    services = {
        'home-repair': {
            'name': 'Home Repair',
            'description': 'Get help with home maintenance, repairs and household improvements.',
            'features': ['Home Maintenance', 'Repair Support', 'Local Professionals']
        },

        'plumbing': {
            'name': 'Plumbing',
            'description': 'Find skilled plumbers for water pipe repairs, leak fixing and plumbing maintenance.',
            'features': ['Pipe Repair', 'Leak Fixing', 'Bathroom Maintenance']
        },

        'electrical': {
            'name': 'Electrical Services',
            'description': 'Connect with electricians for electrical repairs and installations.',
            'features': ['Wiring Support', 'Electrical Repairs', 'Light Installation']
        },

        'cleaning': {
            'name': 'Cleaning Services',
            'description': 'Find local cleaning professionals for your home and surroundings.',
            'features': ['Home Cleaning', 'Deep Cleaning', 'Kitchen Cleaning']
        },

        'tuition': {
            'name': 'Tuition & Education',
            'description': 'Find tutors and educational support in your neighbourhood.',
            'features': ['Home Tuition', 'Subject Support', 'Personal Coaching']
        },

        'gardening': {
            'name': 'Gardening',
            'description': 'Connect with gardening professionals for plant care and garden maintenance.',
            'features': ['Plant Care', 'Garden Maintenance', 'Landscaping']
        }
    }

    service = services.get(service_slug)

    if not service:
        return render(request, 'service_detail.html', {'service': None})

    return render(request, 'service_detail.html', {
        'service': service
    })