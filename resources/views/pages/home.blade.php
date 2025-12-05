@extends('layouts.public')

@section('title', 'Inicio')

@section('content')

    <div class="hero-wrapper position-relative">
        <div class="hero d-flex align-items-start justify-content-center text-center">
            <div class="container">

                <h1 class="fw-bold mb-3">
                    <span class="d-block display-1 fw-bold">El cambio</span>
                    <span class="d-block display-1 fw-bold">comienza aquí<span class="text-danger">.</span></span>
                </h1>

                <p class="lead text-secondary mb-4">
                    Únete a <span class="fw-bold text-dark">567.588.723</span> personas que están impulsando un cambio real en sus comunidades.
                </p>

                <div class="d-flex flex-column flex-md-row justify-content-center gap-3">
                    <a href="{{'/petitions/create'}}" class="btn btn-warning btn-lg fw-bold px-4">Crear una petición</a>
                    <a href="#" class="btn btn-outline-dark btn-lg fw-bold px-4">Comenzar con IA</a>
                </div>

                <div class="floating-images">

                    <div class="float-img" style="top: 100px; left: 5%;">
                        <img src="https://picsum.photos/200" class="img-circle shadow">
                        <div class="badge-box">
                            <span class="badge bg-white text-danger fw-bold">● ¡Victoria!</span><br>
                            <small class="text-dark">157.929 firmas</small>
                        </div>
                    </div>

                    <div class="float-img" style="top: 80px; right: 5%;">
                        <img src="https://picsum.photos/201" class="img-circle shadow">
                        <div class="badge-box">
                            <span class="badge bg-white text-danger fw-bold">● ¡Victoria!</span><br>
                            <small class="text-dark">162.845 firmas</small>
                        </div>
                    </div>

                    <div class="float-img" style="bottom: 80px; left: 10%;">
                        <img src="https://picsum.photos/202" class="img-circle shadow">
                        <div class="badge-box">
                            <span class="badge bg-white text-danger fw-bold">● ¡Victoria!</span><br>
                            <small class="text-dark">96.240 firmas</small>
                        </div>
                    </div>

                    <div class="float-img" style="bottom: 60px; right: 10%;">
                        <img src="https://picsum.photos/203" class="img-circle shadow">
                        <div class="badge-box">
                            <span class="badge bg-white text-danger fw-bold">● ¡Victoria!</span><br>
                            <small class="text-dark">141.336 firmas</small>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    </div>

    <div class="container py-6 mt-5">
        <h2 class="fw-bold text-center mb-5">Usar la plataforma de peticiones n.º1 del mundo es fácil</h2>

        <div class="row text-center g-4">

            <div class="col-md-4">
                <div class="step-box p-4 h-100">
                    <div class="step-number mb-2">1</div>
                    <h5 class="fw-bold mb-1">Crea una petición en dos minutos</h5>
                    <p class="mb-0">Más de 2.000 nuevas cada día</p>
                </div>
            </div>

            <div class="col-md-4">
                <div class="step-box p-4 h-100">
                    <div class="step-number mb-2">2</div>
                    <h5 class="fw-bold mb-1">Consigue apoyo gracias a nuestra gran comunidad</h5>
                    <p class="mb-0">Más de 500.000 firmas diarias</p>
                </div>
            </div>

            <div class="col-md-4">
                <div class="step-box p-4 h-100">
                    <div class="step-number mb-2">3</div>
                    <h5 class="fw-bold mb-1">Llega hasta los responsables gracias a nuestra red</h5>
                    <p class="mb-0">Más de 1.000 notificados a diario</p>
                </div>
            </div>

        </div>

    </div>

@endsection
